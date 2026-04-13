"""Environment for a 1-D row of rooms used by the vacuum agent simulation.

Each room is represented as a tuple: (status, level)
 - status: 'clean' or 'dirty'
 - level: integer dirtiness level (0 for clean rooms)

Parameters exposed by the constructor:
 - n: number of rooms (N)
 - p_redirty: probability a clean room becomes dirty at each redirty step
 - p_initial_dirty: probability a room is initialized as dirty
 - seed: optional random seed for reproducible experiments
"""

import random


class Environment:
    """A simple stochastic environment of N rooms.

    The environment supports querying a room status, cleaning a room,
    and a 'redirty' update that may make clean rooms dirty again.
    """

    def __init__(self, n, p_redirty=0.10, p_initial_dirty=0.5, seed=None):
        # Allow experiments to be repeatable when seed is provided in order to reproduce the same exact starting environment.
        if seed is not None:
            random.seed(seed)
        self.N = int(n)
        self.p_redirty = float(p_redirty)

        # Build initial rooms list. Each room is ('clean', 0) or
        # ('dirty', level) where level is an integer cost to clean.
        self.rooms = []
        for _ in range(self.N):
            if random.random() < p_initial_dirty:
                # Dirty rooms get a random dirt level between 1 and 5.
                self.rooms.append(('dirty', random.randint(1, 5)))
            else:
                self.rooms.append(('clean', 0))

    def in_bounds(self, idx):
        """Return True if idx is a valid room index (from 0 to N-1)."""
        return 0 <= idx < self.N

    def status(self, idx):
        """Return (status, level) tuple for room at index idx.

        Assumes caller provides a valid index. This mirrors a percept the
        agent might receive when located at idx.
        """
        return self.rooms[idx]

    def all_clean(self):
        """Return True when every room in the environment is clean."""
        return all(s == 'clean' for s, _ in self.rooms) #This is a concise way of looping through the rooms

    def clean_room(self, idx):
        """Set room idx to clean with level 0.

        This models the effect of the agent performing the 'Suck' action.
        """
        self.rooms[idx] = ('clean', 0)

    def redirty_step(self):
        """Stochastically turn some clean rooms into dirty rooms.

        For each room that is currently clean, with probability p_redirty
        it becomes dirty with a random dirt level between 1 and 5. This
        represents environmental dynamics that can undo the agent's work.
        """
        updated = []
        for (s, lvl) in self.rooms:
            if s == 'clean' and random.random() < self.p_redirty:
                updated.append(('dirty', random.randint(1, 5)))
            else:
                updated.append((s, lvl))
        self.rooms = updated