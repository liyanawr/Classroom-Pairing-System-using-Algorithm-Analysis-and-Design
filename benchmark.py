import time
import random
import matplotlib.pyplot as plt
from solution import greedy_pairing, brute_force_pairing

def generate_dummy_students(n):
    """
    Generates a list of N random students to simulate a classroom environment.
    This allows us to stress-test the algorithms without needing a massive CSV file.
    """
    return [{'ID': str(i), 'Name': f'S{i}', 'Mathematics': random.randint(40,100), 
             'Biology': random.randint(40,100), 'Physics': random.randint(40,100), 
             'Chemistry': random.randint(40,100)} for i in range(n)]

def run_benchmarks():
    """
    Executes the time complexity experiments.
    - Greedy runs in Polynomial Time O(N^2), so it easily handles N=64.
    - Brute Force runs in Factorial Time O(N!), so it will crash the PC if N > 12.
    """
    print("="*65 + "\n ALGORITHM TIME COMPLEXITY BENCHMARK (GREEDY VS BRUTE FORCE)\n" + "="*65)
    print(f"{'N (Students)':<15} | {'Greedy O(N^2)':<20} | {'Brute Force O(N!)':<20}\n" + "-" * 65)
    
    # Test cases representing classroom sizes
    n_vals = [4, 6, 8, 10, 12, 16, 32, 64]
    n_g, t_g, n_b, t_b = [], [], [], []
    
    for n in n_vals:
        data = generate_dummy_students(n)
        
        # --- TEST 1: GREEDY ALGORITHM ---
        start = time.perf_counter()
        greedy_pairing(data)
        g_time = (time.perf_counter() - start) * 1000 # Convert to milliseconds
        n_g.append(n); t_g.append(g_time)
        
        # --- TEST 2: BRUTE FORCE ALGORITHM ---
        # SAFEGUARD: Factorial time O(N!) explodes past N=12. 
        # We stop it here to prevent system memory overload.
        if n <= 12: 
            start = time.perf_counter()
            brute_force_pairing(data)
            b_time = (time.perf_counter() - start) * 1000
            n_b.append(n); t_b.append(b_time)
            print(f"{n:<15} | {g_time:<17.4f} ms | {b_time:<17.4f} ms")
        else:
            print(f"{n:<15} | {g_time:<17.4f} ms | {'TIMEOUT / OVERLOAD':<20}")

    # Display analysis for beginners
    print("\n--- ANALYSIS ---")
    print("Notice what happened at N=12 and beyond?")
    print("> GREEDY handles large classrooms easily because it makes fast local choices (Polynomial).")
    print("> BRUTE FORCE explodes in time because it checks EVERY possible combination (Factorial).")
    print("> If we ran Brute Force for N=32, the computer would take millions of years :O )")
    return n_g, t_g, n_b, t_b

if __name__ == "__main__":
    # Run the tests and plot the data using matplotlib
    n_g, t_g, n_b, t_b = run_benchmarks()
    
    plt.figure(figsize=(9, 5))
    plt.plot(n_g, t_g, label='Greedy (Polynomial O(N^2))', marker='o', color='blue')
    plt.plot(n_b, t_b, label='Brute Force (Factorial O(N!))', marker='x', color='red')
    
    plt.title('Algorithm Time Complexity: Greedy vs Brute Force')
    plt.xlabel('Number of Students (N)')
    plt.ylabel('Execution Time (ms)')
    plt.legend()
    plt.grid(True, linestyle='--')
    
    plt.savefig('Figure_3_2_Complexity_Graph.png')
    print("Graph Saved as 'Figure_3_2_Complexity_Graph.png'!")
    plt.show()