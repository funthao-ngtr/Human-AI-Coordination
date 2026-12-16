"""Shared actor-critic and supervised role-conditioned human policy."""
import torch
from torch import nn
from .contract import DIM,NA

class ActorCritic(nn.Module):
    def __init__(self):
        super().__init__()
        # Match the archived H1N pilot MLP (shared trunk).
        self.body=nn.Sequential(nn.Linear(DIM,64),nn.Tanh(),nn.Linear(64,64),nn.Tanh())
        self.actor=nn.Linear(64,NA);self.critic=nn.Linear(64,1)
        for m in self.modules():
            if isinstance(m,nn.Linear):nn.init.orthogonal_(m.weight,2**.5);nn.init.zeros_(m.bias)
        nn.init.orthogonal_(self.actor.weight,.01);nn.init.orthogonal_(self.critic.weight,1.)
    def forward(self,x):
        z=self.body(x)
        return self.actor(z),self.critic(z).squeeze(-1)

class HumanPolicy(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(DIM,64),nn.ReLU(),nn.Linear(64,64),nn.ReLU(),nn.Linear(64,NA))
    def forward(self,x):return self.net(x)

def sample(logits,mode='stochastic',rng=None):
    if mode=='greedy':return logits.argmax(-1)
    if mode!='stochastic':raise ValueError('Invalid evaluation mode')
    return torch.multinomial(logits.softmax(-1).reshape(-1,NA),1,generator=rng).reshape(logits.shape[:-1])
