from incidentlab.env.state import IncidentState


class RewardCalculator:
    def __init__(self):
        pass

    def compute(
        self,
        prev_state: IncidentState,
        new_state: IncidentState,
    ) -> float:
        reward = 0.0

        # -----------------------------
        # 1. Health improvement reward
        # -----------------------------
        if not prev_state.is_healthy() and new_state.is_healthy():
            reward += 1.0  # full success

        # -----------------------------
        # 2. Partial improvements
        # -----------------------------

        # error rate improvement
        if new_state.metrics.error_rate < prev_state.metrics.error_rate:
            reward += 0.3

        # latency improvement
        if new_state.metrics.latency_ms < prev_state.metrics.latency_ms:
            reward += 0.2

        # CPU improvement
        if new_state.metrics.cpu_usage < prev_state.metrics.cpu_usage:
            reward += 0.2

        # -----------------------------
        # 3. Useful actions
        # -----------------------------
        if new_state.last_action and "check_logs" in new_state.last_action:
            reward += 0.1

        # -----------------------------
        # 4. Bad actions (penalty)
        # -----------------------------
        if new_state.metrics.error_rate > prev_state.metrics.error_rate:
            reward -= 0.3

        if new_state.metrics.cpu_usage > prev_state.metrics.cpu_usage:
            reward -= 0.2

        # useless restart
        if (
            new_state.last_action
            and "restart_service" in new_state.last_action
            and prev_state.service.status == "healthy"
        ):
            reward -= 0.2

        # -----------------------------
        # 5. Keep reward bounded
        # -----------------------------
        reward = max(min(reward, 1.0), -1.0)

        return reward