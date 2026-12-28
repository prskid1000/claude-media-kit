"""calm: averages still parts of a clip over time, so that walls and drawn backgrounds do not crawl."""
import torch
import torch.nn.functional as F
import comfy.model_management as mm
from comfy_api.latest import ComfyExtension, io


def soft(x, r):
    """Mean over a square of 2r+1 pixels: one noisy pixel is not movement, a whole patch is."""
    return F.avg_pool2d(F.pad(x, (r, r, r, r), mode="replicate"), 2 * r + 1, stride=1)


class KitCalm(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(node_id="KitCalm", display_name="Calm still parts", category="kit",
                         inputs=[io.Image.Input("images"),
                                 io.Int.Input("reach", default=3, min=1, max=12, tooltip="frames before and after"),
                                 io.Float.Input("limit", default=0.03, min=0.002, max=0.3, step=0.001, tooltip="a patch that differs more than this moved")],
                         outputs=[io.Image.Output()])

    @classmethod
    def execute(cls, images, reach, limit):
        dev, n = mm.get_torch_device(), images.shape[0]
        get = lambda i: images[i:i + 1, ..., :3].to(dev, torch.float32).movedim(-1, 1)
        r = min(4, (min(images.shape[1:3]) - 1) // 2)
        out = images.clone()
        near = {}   # only the frames in reach are on the card
        for t in range(n):
            mm.throw_exception_if_processing_interrupted()
            near = {i: near[i] if i in near else get(i) for i in range(max(0, t - reach), min(n, t + reach + 1))}
            here, total, weight = near[t], near[t].clone(), 1.0
            for step in (-1, 1):
                still = torch.ones_like(here[:, :1])   # once moved, frames further away do not count again
                for i in range(t + step, t + step * (reach + 1), step):
                    if i not in near:
                        break
                    d = soft((near[i] - here).mean(1, True), r).abs() + soft((near[i] - here).abs().mean(1, True), r) / 3
                    still = torch.minimum(still, torch.exp(-(d / limit) ** 2))
                    total = total + near[i] * still
                    weight = weight + still
            out[t, ..., :3] = (total / weight).movedim(1, -1)[0].to(out.device, out.dtype)
        return io.NodeOutput(out)


class Plugin(ComfyExtension):
    async def get_node_list(self):
        return [KitCalm]


async def comfy_entrypoint():
    return Plugin()
