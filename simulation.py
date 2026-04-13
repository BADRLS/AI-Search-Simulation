"""Simulation loop that drives the agent inside the environment.

The Simulation encapsulates a simple decision routine: prefer cleaning
the current room if dirty and affordable, otherwise move right if
possible, otherwise move left. Each time-step the environment may
stochastically redirty clean rooms.
"""

from environment import Environment
from agent import Agent


class Simulation:
    """Run an agent in the environment for up to T steps.

    The Simulation stores a snapshot of initial energy to compute
    energy consumed for reporting purposes.
    """

    def __init__(self, env: Environment, agent: Agent, T: int):
        self.env = env
        self.agent = agent
        self.T = int(T)
        # Capture initial energy so we can report consumption later
        self.initial_energy = agent.energy

    def _choose_action(self):
        """Simple action-selection policy (returns action name string).

        Policy rules (priority order):
        1. If current room is dirty and agent has enough energy -> Suck
        2. Else if can move right and afford movement -> MoveRight
        3. Else if can move left and afford movement -> MoveLeft
        4. Otherwise -> NoOp
        """
        loc, status, level, energy = self.agent.perceive(self.env)

        if status == 'dirty' and energy >= level:
            return "Suck"
        if loc < self.env.N - 1 and energy >= 2:
            return "MoveRight"
        if loc > 0 and energy >= 2:
            return "MoveLeft"

        return "NoOp" #no operation

    def _act(self, action):
        """Execute the given action by delegating to the agent.

        Returns True when an action actually changed the environment or
        the agent state. Returns False if the requested action could not
        be performed (insufficient energy or out-of-bounds move).
        """
        if action == "Suck":
            return self.agent.suck(self.env)
        if action == "MoveRight":
            return self.agent.move_right(self.env)
        if action == "MoveLeft":
            return self.agent.move_left(self.env)

        return False

    def run(self):
        """Run the simulation until a stopping condition.

        Stopping conditions are:
        - All rooms are clean
        - Agent cannot afford any useful action
        - Reached maximum number of time steps T

        At each step we choose and perform an action (or NoOp), then
        perform the environment's redirty dynamics. The method returns
        a dictionary summarizing final state and statistics.
        """
        steps = 0
        reason = ""

        while steps < self.T:
            # Terminate early if environment is already clean
            if self.env.all_clean():
                reason = "All rooms clean."
                break

            # If agent doesn't have enough energy to do anything useful
            if not self.agent.can_afford_any_action(self.env):
                # Record that we observed a NoOp due to lack of energy
                self.agent.actions.append("NoOp")
                reason = "Out of usable energy for any action."
                break

            action = self._choose_action()
            ok = self._act(action)
            # If the chosen action could not be performed, record NoOp
            if not ok and action != "NoOp":
                self.agent.actions.append("NoOp")

            # Environment dynamics: some clean rooms might become dirty
            self.env.redirty_step()

            steps += 1

        if steps >= self.T and reason == "":
            reason = f"Reached max steps T={self.T}."

        result = {
            "final_rooms": list(self.env.rooms),
            "rooms_cleaned": len(self.agent.cleaned),
            "energy_consumed": self.initial_energy - self.agent.energy,
            "energy_remaining": self.agent.energy,
            "actions": list(self.agent.actions),
            "steps_taken": steps,
            "terminated_reason": reason,
        }
        return result