import csv
import math

# ---------------------------------------------------------------------------
# EUCLIDEAN DISTANCE  (the "similarity score" formula)
# ---------------------------------------------------------------------------
def calculate_euclidean_distance(student1, student2):
    """
    Calculates the similarity score between two students using Euclidean distance.
    Lower distance means higher similarity.
    """
    subjects = ['Mathematics', 'Biology', 'Physics', 'Chemistry'] 
    total_squared_diff = 0

    # loop through each subject
    # find score difference, then square it and accumulate
    for sub in subjects:
        diff = float(student1[sub]) - float(student2[sub]) 
        total_squared_diff += diff ** 2
    return math.sqrt(total_squared_diff)

# ---------------------------------------------------------------------------
# GREEDY PAIRING ALGORITHM
# ---------------------------------------------------------------------------
def greedy_pairing(students_list):
    """
    Greedy Approach: 
    Repeatedly finds the absolute closest pair remaining in the pool, 
    pairs them up and removes them.
    """
    students = students_list.copy()
    pairs = []
    
    while len(students) > 1:
        min_dist = float('inf')
        best_pair = None
        
        # Find closest pair
        for i in range(len(students)):
            for j in range(i + 1, len(students)):
                dist = calculate_euclidean_distance(students[i], students[j])
                if dist < min_dist:
                    min_dist = dist
                    best_pair = (students[i], students[j])
                    
        # Record and remove
        pairs.append((best_pair[0], best_pair[1], min_dist))
        students.remove(best_pair[0])
        students.remove(best_pair[1])
        
    solo = students[0] if students else None
    return pairs, solo

# ---------------------------------------------------------------------------
# BRUTE FORCE PAIRING ALGORITHM
# ---------------------------------------------------------------------------
def brute_force_pairing(students_list):
    """
    Brute Force Approach:
    Evaluates every possible seating configuration to find the global minimum.
    """
    def get_all_configs(pool):
        if len(pool) < 2: return [[[], pool[0] if pool else None]]
        
        configs = []
        s1 = pool[0]
        
        for i in range(1, len(pool)):
            s2 = pool[i]
            dist = calculate_euclidean_distance(s1, s2)
            remaining = pool[1:i] + pool[i+1:]
            
            for sub_pairs, solo in get_all_configs(remaining):
                configs.append(([(s1, s2, dist)] + sub_pairs, solo))
        return configs

    all_charts = get_all_configs(students_list.copy())
    
    best_chart = None
    min_total = float('inf')
    
    for chart, solo in all_charts:
        total = sum(d for _, _, d in chart)
        if total < min_total:
            min_total = total
            best_chart = (chart, solo)
            
    return best_chart[0], best_chart[1]

# ---------------------------------------------------------------------------
# CSV LOADER
# ---------------------------------------------------------------------------
def load_students_from_csv(file_path):
    students = []
    with open(file_path, mode='r') as file: 
        reader = csv.DictReader(file) 
        for row in reader:
            students.append(row) 
    return students

# ---------------------------------------------------------------------------
# --- MAIN PROGRAM EXECUTION SWITCH ---
# --------------------------------------------------------------------------- 
if __name__ == "__main__":
    print("="*45)
    print(" CLASSROOM PAIRING SYSTEM: ALGORITHM ENGINE")
    print("="*45)
    print("Select the dataset you want to process:")
    print("1. Even Number of Students (students.csv)")
    print("2. Odd Number of Students (students_odd.csv)")
    
    # Prompt the user to choose
    choice = input("\nEnter your choice (1 or 2): ").strip()
    
    if choice == '2':
        target_file = 'students_odd.csv'
    else:
        target_file = 'students.csv'
        
    # read data from CSV file
    classroom = load_students_from_csv(target_file)
    print(f"\nLoaded {len(classroom)} students successfully from {target_file}.\n")   
    
    # execute and display the Greedy Algorithm results
    print("=== RUNNING GREEDY PAIRING ===")
    g_pairs, g_solo = greedy_pairing(classroom)
    for s1, s2, d in g_pairs:
        print(f"Pair: {s1['Name']} & {s2['Name']} | Distance: {d:.2f}")
    if g_solo:
        print(f"Unpaired Solo Desk: {g_solo['Name']}")
    print(f"Total Distance: {sum(d for _,_,d in g_pairs):.2f}\n")

    # execute and display the Brute Force Algorithm results   
    print("=== RUNNING BRUTE FORCE PAIRING ===")
    bf_pairs, bf_solo = brute_force_pairing(classroom)
    for s1, s2, d in bf_pairs:
        print(f"Pair: {s1['Name']} & {s2['Name']} | Distance: {d:.2f}")
    if bf_solo:
        print(f"Unpaired Solo Desk: {bf_solo['Name']}")
    print(f"Total Distance: {sum(d for _,_,d in bf_pairs):.2f}\n")