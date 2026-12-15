"""Configurable shared policy; role is supplied by the observation encoder."""
import torch
from torch import nn

class HumanModel(nn.Module):
    def __init__(self, obs_dim, action_dim, hidden=(256, 128)):
        super().__init__()
        self.config = dict(obs_dim=obs_dim, action_dim=action_dim, hidden=list(hidden))
        layers = []
        for a, b in zip([obs_dim, *hidden], hidden):
            layers.extend([nn.Linear(a,b), nn.ReLU()])
        layers.append(nn.Linear(hidden[-1] if hidden else obs_dim, action_dim))
        self.net = nn.Sequential(*layers)

    def forward(self, obs):
        return self.net(obs)

    @torch.inference_mode()
    def act(self, obs, deterministic=False):
        x = torch.as_tensor(obs, dtype=torch.float32, device=next(self.parameters()).device)
        logits = self(x)
        return logits.argmax(-1) if deterministic else torch.distributions.Categorical(logits=logits).sample()

def load_policy(path, *, interface_id, device="cpu"):
    ckpt = torch.load(path, map_location=device, weights_only=True)
    if ckpt["interface_id"] != interface_id:
        raise ValueError("Observation/action interface mismatch")
    model = HumanModel(**ckpt["model_config"]).to(device)
    model.load_state_dict(ckpt["model"])
    return model.eval()
