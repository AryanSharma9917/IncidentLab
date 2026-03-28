from typing import Tuple, Dict, Any
import random

from incidentlab.env.state import IncidentState, ServiceStatus, SystemMetrics
from incidentlab.env.actions import Action
from incidentlab.env.simulator import Simulator
from incidentlab.env.reward import RewardCalculator


class IncidentEnv:
    def __init__(self, max_steps: int = 20):
        self.simulator = Simulator()
        self.reward_calc = RewardCalculator()
        self.max_steps = max_steps

        self.current_state: IncidentState | None = None
        self.steps_taken = 0

    # -----------------------------------
    # RESET
    # -----------------------------------
    def reset(self) -> IncidentState:
        """
        Start a new episode with a random incident
        """
        self.steps_taken = 0

        self.current_state = self._generate_initial_state()
        return self.current_state

    # -----------------------------------
    # STEP
    # -----------------------------------
    def step(self, action: Action) -> Tuple[IncidentState, float, bool, Dict[str, Any]]:
        """
        Apply action → return (state, reward, done, info)
        """
        if self.current_state is None:
            raise ValueError("Environment not initialized. Call reset() first.")

        prev_state = self.current_state

        # apply action
        new_state = self.simulator.apply_action(prev_state, action)

        # compute reward
        reward = self.reward_calc.compute(prev_state, new_state)

        # update state
        self.current_state = new_state
        self.steps_taken += 1

        # done condition
        done = False
        if new_state.is_healthy():
            done = True

        if self.steps_taken >= self.max_steps:
            done = True

        info = {
            "steps_taken": self.steps_taken,
            "is_healthy": new_state.is_healthy(),
        }

        return new_state, reward, done, info

    # -----------------------------------
    # STATE (getter)
    # -----------------------------------
    def state(self) -> IncidentState:
        if self.current_state is None:
            raise ValueError("Environment not initialized. Call reset() first.")
        return self.current_state

    # -----------------------------------
    # INITIAL STATE GENERATOR
    # -----------------------------------
    def _generate_initial_state(self) -> IncidentState:
        """
        Create different incident scenarios randomly
        """

        scenarios = [
            self._service_down_scenario,
            self._high_cpu_scenario,
            self._bad_deploy_scenario,
        ]

        scenario_fn = random.choice(scenarios)
        return scenario_fn()

    # -----------------------------------
    # SCENARIOS
    # -----------------------------------

    def _service_down_scenario(self) -> IncidentState:
        return IncidentState(
            service=ServiceStatus(status="down", version="v1.2"),
            metrics=SystemMetrics(
                cpu_usage=20,
                memory_usage=40,
                error_rate=0.9,
                latency_ms=500,
            ),
            logs="service crashed due to unknown error",
        )

    def _high_cpu_scenario(self) -> IncidentState:
        return IncidentState(
            service=ServiceStatus(status="degraded", version="v1.2"),
            metrics=SystemMetrics(
                cpu_usage=95,
                memory_usage=70,
                error_rate=0.3,
                latency_ms=300,
            ),
            logs="high CPU usage detected",
        )

    def _bad_deploy_scenario(self) -> IncidentState:
        return IncidentState(
            service=ServiceStatus(status="degraded", version="v2.0"),
            metrics=SystemMetrics(
                cpu_usage=60,
                memory_usage=60,
                error_rate=0.6,
                latency_ms=400,
            ),
            logs="database connection timeout",
        )