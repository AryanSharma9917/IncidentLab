from pydantic import BaseModel
from typing import Literal, Optional


# All possible action types
ActionType = Literal[
    "restart_service",
    "scale_up",
    "scale_down",
    "check_logs",
    "rollback_deploy",
    "update_env_var",
    "noop",
]


class Action(BaseModel):
    action_type: ActionType
    target: Optional[str] = None
    value: Optional[str] = None

    def __str__(self) -> str:
        if self.target and self.value:
            return f"{self.action_type}({self.target}={self.value})"
        if self.target:
            return f"{self.action_type}({self.target})"
        return self.action_type