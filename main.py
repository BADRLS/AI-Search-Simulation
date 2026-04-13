"""
This script prompts the user for the number of rooms and the maximum
number of simulation steps (both have defaults when invalid input is
provided). It then constructs the environment and agent, runs the
simulation, and prints a short report.
"""

from environment import Environment
from agent import Agent
from simulation import Simulation


def main():
    # Prompt the user with simple fallbacks for invalid input
    try:
        n = int(input("Enter number of rooms: "))
    except:
        n = 10
    try:
        t = int(input("Enter max steps: "))
    except:
        t = 100

    # Create environment and agent
    env = Environment(n=n)
    agent = Agent(n_rooms=n)

    # Run simulation
    sim = Simulation(env, agent, t)
    result = sim.run()

    # Print a concise report summarizing the run
    print("Simulation Report:")
    print(f"Termination reason: {result['terminated_reason']}")
    print(f"Steps taken: {result['steps_taken']}")
    print(f"Final rooms: {result['final_rooms']}")
    print(f"Rooms cleaned (unique): {result['rooms_cleaned']}")
    print(f"Energy consumed: {result['energy_consumed']}")
    print(f"Energy remaining: {result['energy_remaining']}")
    print(f"Actions: {result['actions']}")

main()