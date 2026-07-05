# Acadiar Mojo Kernel Blueprint
# STATUS: Reference kernel. Python fallback is used when Mojo is unavailable.

fn calculate_dominance(user_stake: Float64, total_pool: Float64) -> Float64:
    if total_pool <= 0.0:
        return 0.0
    let dominance = (user_stake / total_pool) * 100.0
    return dominance

struct RiskGate:
    var max_drawdown: Float64
    var current_balance: Float64
    var max_position_fraction: Float64

    fn __init__(inout self, max_dd: Float64, balance: Float64, max_pos: Float64):
        self.max_drawdown = max_dd
        self.current_balance = balance
        self.max_position_fraction = max_pos

    fn is_safe_action(self, amount: Float64, projected_loss: Float64) -> Bool:
        if projected_loss > (self.current_balance * self.max_drawdown):
            return False
        if amount > (self.current_balance * self.max_position_fraction):
            return False
        return True
