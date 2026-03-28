from copy import deepcopy
from incidentlab.env.state import IncidentState
from incidentlab.env.actions import Action


class Simulator:
    def __init__(self):
        pass

    def apply_action(self, state: IncidentState, action: Action) -> IncidentState:
        """
        Takes current state + action → returns new state
        """
        new_state = deepcopy(state)

        # track last action
        new_state.last_action = str(action)

        # --- ACTION LOGIC ---

        if action.action_type == "restart_service":
            return self._restart_service(new_state)

        elif action.action_type == "scale_up":
            return self._scale_up(new_state)

        elif action.action_type == "scale_down":
            return self._scale_down(new_state)

        elif action.action_type == "check_logs":
            return self._check_logs(new_state)

        elif action.action_type == "rollback_deploy":
            return self._rollback(new_state)

        elif action.action_type == "update_env_var":
            return self._update_env(new_state, action)

        elif action.action_type == "noop":
            return new_state

        return new_state

    # -----------------------------
    # Individual action handlers
    # -----------------------------

    def _restart_service(self, state: IncidentState) -> IncidentState:
        if state.service.status == "down":
            state.service.status = "healthy"
            state.metrics.error_rate *= 0.2
            state.metrics.latency_ms *= 0.5
            state.logs = "service restarted successfully"
        else:
            state.logs = "restart had no effect"

        return state

    def _scale_up(self, state: IncidentState) -> IncidentState:
        state.metrics.cpu_usage *= 0.7
        state.metrics.latency_ms *= 0.8
        state.logs = "scaled up resources"

        if state.metrics.cpu_usage < 70:
            state.service.status = "healthy"

        return state

    def _scale_down(self, state: IncidentState) -> IncidentState:
        state.metrics.cpu_usage *= 1.2
        state.metrics.latency_ms *= 1.1
        state.logs = "scaled down resources"

        if state.metrics.cpu_usage > 90:
            state.service.status = "degraded"

        return state

    def _check_logs(self, state: IncidentState) -> IncidentState:
        # No change, but useful info
        state.logs = state.logs  # keeps same logs
        return state

    def _rollback(self, state: IncidentState) -> IncidentState:
        if state.service.version != "v1.0":
            state.service.version = "v1.0"
            state.metrics.error_rate *= 0.3
            state.logs = "rollback successful"
            state.service.status = "healthy"
        else:
            state.logs = "already stable version"

        return state

    def _update_env(self, state: IncidentState, action: Action) -> IncidentState:
        if action.target == "DB_TIMEOUT":
            state.metrics.error_rate *= 0.5
            state.logs = "updated DB timeout"
            if state.metrics.error_rate < 0.1:
                state.service.status = "healthy"
        else:
            state.logs = "env update had no effect"

        return state