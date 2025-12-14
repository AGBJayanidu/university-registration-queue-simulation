import simpy
import random
import statistics

# -------------------------------------------------
# Simulation Parameters
# -------------------------------------------------
RANDOM_SEED = 42
SERVICE_RATE = 20            # μ = 20 students/hour
ARRIVAL_RATE = 14            # λ = 14 students/hour
SIM_TIME = 8 * 60            # 8 hours (in minutes)

# Convert rates to minutes
MEAN_SERVICE_TIME = 60 / SERVICE_RATE
MEAN_INTERARRIVAL = 60 / ARRIVAL_RATE

waiting_times = []


# -------------------------------------------------
# Student Process (Arrival, Waiting, Service)
# -------------------------------------------------
def student(env, name, counter):
    arrival_time = env.now

    with counter.request() as req:
        yield req

        # Time spent waiting in queue
        wait = env.now - arrival_time
        waiting_times.append(wait)

        # Service time follows exponential distribution
        service_time = random.expovariate(1.0 / MEAN_SERVICE_TIME)
        yield env.timeout(service_time)


# -------------------------------------------------
# Student Arrivals Generator
# -------------------------------------------------
def student_arrivals(env, counter):
    i = 0
    while True:
        # Time between arrivals
        interarrival = random.expovariate(1.0 / MEAN_INTERARRIVAL)
        yield env.timeout(interarrival)

        i += 1
        env.process(student(env, f"Student {i}", counter))


# -------------------------------------------------
# Run Simulation
# -------------------------------------------------
def run_simulation():
    random.seed(RANDOM_SEED)
    env = simpy.Environment()
    counter = simpy.Resource(env, capacity=1)   # Single registration officer

    env.process(student_arrivals(env, counter))
    env.run(until=SIM_TIME)

    return waiting_times


# -------------------------------------------------
# Main Execution
# -------------------------------------------------
if __name__ == "__main__":
    waits = run_simulation()

    print("Simulation Completed")
    print(f"Total students served: {len(waits)}")
    print(f"Average waiting time: {statistics.mean(waits):.2f} minutes")
    print(f"Maximum waiting time: {max(waits):.2f} minutes")
