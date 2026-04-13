"""Agent implementation for a simple vacuum-cleaner style environment.

The Agent keeps track of its current location, available energy, the
sequence of actions it has taken, and a set of unique rooms it has
successfully cleaned. Actions cost energy (sucking costs the room's
dirty-level, moving costs 2 energy units). The agent starts at room 0.

Types and contracts (informal):
- __init__(n_rooms): sets starting energy proportional to number of rooms
- perceive(env) -> (location, status, level, energy)
- suck(env) -> bool : attempts to clean current room and returns whether
  the action was performed
- move_left/move_right(env) -> bool : attempt to move, return True on success
- can_afford_any_action(env) -> bool : whether agent has enough energy to
  perform at least one meaningful action

No environment modification is done except when cleaning a room via
clean_room - movement only updates internal state.
"""

from environment import Environment


class Agent:
    """Simple reflex agent with energy accounting.

    Attributes:
        location (int): index of the room the agent is currently in.
        energy (int): remaining energy units; actions consume energy.
        actions (list[str]): chronological list of action names taken.
        cleaned (set[int]): set of unique room indices that were cleaned.
    """

    def __init__(self, n_rooms):
        # Start at the left-most room (index 0)
        self.location = 0
        # Give the agent some initial energy based on problem size.
        # The multiplier 2.5 is heuristic to allow movement + cleaning.
        self.energy = int(2.5 * n_rooms) #we wrap int() to ensure energy is an integer because you can’t spend half an energy unit to clean or move
        # Keep a history of actions for reporting / debugging
        self.actions = []
        # Track unique cleaned rooms for metrics
        self.cleaned = set()

    def perceive(self, env: Environment):
        """Return a tuple describing the current local percept.

        Returns: (location, status, level, energy)
          - location: current room index
          - status: 'clean' or 'dirty'
          - level: integer dirt level (0 when clean)
          - energy: agent's current energy
        """
        status, level = env.status(self.location)
        return (self.location, status, level, self.energy)

    def suck(self, env: Environment):
        """Attempt to clean the current room.

        Sucking consumes energy equal to the room's dirt level. If there
        is enough energy the environment is updated (room becomes clean),
        the action is recorded and True is returned. Otherwise nothing
        changes and False is returned.
        """
        status, level = env.status(self.location)
        if status == 'dirty' and self.energy >= level:
            self.energy -= level
            env.clean_room(self.location)
            self.actions.append("Suck")
            self.cleaned.add(self.location)
            return True
        return False

    def move_left(self, env: Environment):
        """Move left one room if possible and affordable.

        Moving costs a fixed 2 energy units. Returns True if movement
        occurred, False otherwise (out of bounds or insufficient energy).
        """
        if self.location > 0 and self.energy >= 2:
            self.location -= 1
            self.energy -= 2
            self.actions.append("MoveLeft")
            return True
        return False

    def move_right(self, env: Environment):
        """Move right one room if possible and affordable.

        Moving costs a fixed 2 energy units. Returns True if movement
        occurred, False otherwise (out of bounds or insufficient energy).
        """
        if self.location < env.N - 1 and self.energy >= 2:
            self.location += 1
            self.energy -= 2
            self.actions.append("MoveRight")
            return True
        return False

    def can_afford_any_action(self, env: Environment):
        """Return True if the agent has enough energy to do something useful.

        Useful actions are: sucking current dirty room (cost = level), or
        moving left/right (cost = 2) when movement is possible. This is
        used by the simulation to detect when the agent can no longer
        make progress and should terminate.
        """
        status, level = env.status(self.location)
        # If current room is dirty and we have enough energy to clean it
        if status == 'dirty' and self.energy >= level:
            return True
        # If we have enough energy to move and there exists a neighbour
        if self.energy >= 2 and (self.location > 0 or self.location < env.N - 1):
            return True
        return False