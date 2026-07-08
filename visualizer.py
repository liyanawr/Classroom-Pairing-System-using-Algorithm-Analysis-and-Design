import pygame
import sys
import time
import random
import itertools
import math
from solution import load_students_from_csv, greedy_pairing, brute_force_pairing, calculate_euclidean_distance

BG_COLOR = (250, 245, 255)         # Purple-50: Main Canvas
SIDEBAR_COLOR = (46, 16, 101)      # Purple-950: Sidebar Background
PANEL_BG = (243, 232, 255)         # Purple-100: Secondary Panels
TEXT_DARK = (59, 7, 100)           # Purple-900: Dark Text
TEXT_LIGHT = (107, 33, 168)        # Purple-700: Subtitles/Stats
TEXT_MUTED = (192, 132, 252)       # Purple-400: Sidebar Logs
DESK_COLOR = (255, 255, 255)       # White: Desk Background
DESK_BORDER = (216, 180, 254)      # Purple-300: Desk Outline
DESK_SHADOW = (233, 213, 255)      # Purple-200: Shadow Color
HIGHLIGHT = (168, 85, 247)         # Purple-500: Active/Greedy
OPTIMAL_COLOR = (217, 70, 239)     # Fuchsia-500: Best Path / Brute Force
SOLO_COLOR = (245, 158, 11)        # Amber-500: Odd Student Out
DANGER_COLOR = (225, 29, 72)       # Rose-600: Overload/Timeout

WIDTH, HEIGHT = 1400, 700

class Desk:
    def __init__(self, student, start_x, start_y):
        self.student = student
        self.name = student['Name']
        self.x, self.y = start_x, start_y
        self.target_x, self.target_y = start_x, start_y
        self.color = DESK_BORDER

    def update_animation(self):
        self.x += (self.target_x - self.x) * 0.15
        self.y += (self.target_y - self.y) * 0.15

    def draw(self, screen, name_font, stat_font):
        desk_w, desk_h = 124, 76 
        rect = pygame.Rect(self.x - desk_w//2, self.y - desk_h//2, desk_w, desk_h)
        
        shadow_rect = rect.copy()
        shadow_rect.y += 3
        pygame.draw.rect(screen, DESK_SHADOW, shadow_rect, border_radius=10)
        
        # Main Desk Body
        pygame.draw.rect(screen, DESK_COLOR, rect, border_radius=10)
        
        border_width = 3 if self.color != DESK_BORDER else 1
        pygame.draw.rect(screen, self.color, rect, width=border_width, border_radius=10)
        
        name_surf = name_font.render(self.name, True, TEXT_DARK)
        screen.blit(name_surf, name_surf.get_rect(center=(self.x, self.y - 16)))

        m, b = self.student['Mathematics'], self.student['Biology']
        p, c = self.student['Physics'], self.student['Chemistry']

        stat1_surf = stat_font.render(f"M:{m} | B:{b}", True, TEXT_LIGHT)
        stat2_surf = stat_font.render(f"P:{p} | C:{c}", True, TEXT_LIGHT)
        screen.blit(stat1_surf, stat1_surf.get_rect(center=(self.x, self.y + 6)))
        screen.blit(stat2_surf, stat2_surf.get_rect(center=(self.x, self.y + 22)))

# --- DYNAMIC LAYOUT FUNCTIONS ---
def get_grid_pos(students):
    """Dynamically scales grid spacing so desks never overlap."""
    pos = {}
    n = len(students)
    if n == 0: return pos
    
    cols = 3 if n <= 9 else 4
    rows = math.ceil(n / cols)
    
    area_x, area_y = 280, 90
    area_w, area_h = 700, 560 
    
    cell_w, cell_h = area_w / cols, area_h / rows
    
    for i, s in enumerate(students):
        r, c = i // cols, i % cols
        cx = area_x + (c * cell_w) + (cell_w / 2)
        cy = area_y + (r * cell_h) + (cell_h / 2)
        pos[s['Name']] = (cx, cy)
    return pos

def get_paired_pos(pairs, solo, step_limit=99):
    """Smartly clusters paired desks together and distributes pairs evenly."""
    pos = {}
    total_items = len(pairs) + (1 if solo else 0)
    if total_items == 0: return pos
    
    cols = 2  # Max 2 pairs per row
    rows = math.ceil(total_items / cols)
    
    area_x, area_y = 280, 90
    area_w, area_h = 700, 560
    
    cell_w, cell_h = area_w / cols, area_h / rows
    
    for idx, (s1, s2, dist) in enumerate(pairs):
        if idx < step_limit:
            r, c = idx // cols, idx % cols
            cx = area_x + (c * cell_w) + (cell_w / 2)
            cy = area_y + (r * cell_h) + (cell_h / 2)
            
            pos[s1['Name']] = (cx - 66, cy) 
            pos[s2['Name']] = (cx + 66, cy)
            
    if solo and step_limit >= len(pairs):
        idx = len(pairs)
        r, c = idx // cols, idx % cols
        cx = area_x + (c * cell_w) + (cell_w / 2)
        cy = area_y + (r * cell_h) + (cell_h / 2)
        pos[solo['Name']] = (cx, cy)
        
    return pos

def render_multiline_text(screen, text, x, y, font, color, max_width, line_spacing=24):
    """Cleanly wraps text without cutting off words."""
    words = text.split(' ')
    lines, current_line = [], []
    for word in words:
        if font.size(' '.join(current_line + [word]))[0] < max_width:
            current_line.append(word)
        else:
            lines.append(' '.join(current_line))
            current_line = [word]
    lines.append(' '.join(current_line))
    for i, line in enumerate(lines):
        screen.blit(font.render(line, True, color), (x, y + (i * line_spacing)))

def get_math_breakdown(s1, s2, dist):
    # Extract values for calculation
    m1, m2 = int(s1['Mathematics']), int(s2['Mathematics'])
    b1, b2 = int(s1['Biology']), int(s2['Biology'])
    p1, p2 = int(s1['Physics']), int(s2['Physics'])
    c1, c2 = int(s1['Chemistry']), int(s2['Chemistry'])
    
    # Calculate squared differences
    m_sq = (m1 - m2)**2
    b_sq = (b1 - b2)**2
    p_sq = (p1 - p2)**2
    c_sq = (c1 - c2)**2
    
    # Calculate the sum (Sigma part of the equation)
    total_sum = m_sq + b_sq + p_sq + c_sq
    
    return [
        f"CALCULATING: {s1['Name']} & {s2['Name']}",
        "-"*40,
        f" Math: ({m1} - {m2})² = {m_sq}",
        f" Bio : ({b1} - {b2})² = {b_sq}",
        f" Phys: ({p1} - {p2})² = {p_sq}",
        f" Chem: ({c1} - {c2})² = {c_sq}",
        "-"*40,
        f"= Σ(x - y)² = {total_sum}",
        f"= √{total_sum} = {dist:.2f}"
    ]

# ==============================================================================
# MODE 1: THE SOLUTION VISUALIZER 
# ==============================================================================
def run_solution_mode(target_file):
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"CSC645: Algorithm Tutor - {target_file}")
    clock = pygame.time.Clock()
    
    title_font = pygame.font.SysFont("segoe ui", 24, bold=True)
    header_font = pygame.font.SysFont("segoe ui", 15, bold=True)
    name_font = pygame.font.SysFont("segoe ui", 16, bold=True)
    stat_font = pygame.font.SysFont("segoe ui", 11)
    teach_font = pygame.font.SysFont("segoe ui", 15)
    math_font = pygame.font.SysFont("consolas", 14) 
    
    classroom = load_students_from_csv(target_file)
    g_pairs, g_solo = greedy_pairing(classroom)
    bf_pairs, bf_solo = brute_force_pairing(classroom)
    
    all_combinations = []
    for s1, s2 in itertools.combinations(classroom, 2):
        all_combinations.append((s1['Name'], s2['Name'], calculate_euclidean_distance(s1, s2)))
    all_combinations.sort(key=lambda x: x[2])
    
    grid_pos = get_grid_pos(classroom)
    desks = {s['Name']: Desk(s, grid_pos[s['Name']][0], grid_pos[s['Name']][1]) for s in classroom}

    state, max_states = 0, len(g_pairs) + 4
    
    running = True
    while running:
        screen.fill(BG_COLOR)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_RIGHT, pygame.K_SPACE]: state = min(state + 1, max_states)
                elif event.key == pygame.K_LEFT: state = max(state - 1, 0)
                elif event.key == pygame.K_ESCAPE: return

        title, explanation, logs = "", "", []

        for d in desks.values():
            d.target_x, d.target_y = grid_pos[d.name]
            d.color = DESK_BORDER

        if state == 0:
            title = f"Step 0: Initial Layout ({len(classroom)} Students)"
            explanation = f"Let's match these {len(classroom)} students! The goal is to pair them up so that students with similar grades sit together."
            logs = ["Waiting to start...", "Press RIGHT ARROW to begin."]
        
        elif 0 < state <= len(g_pairs):
            pair_idx = state - 1
            s1, s2, dist = g_pairs[pair_idx]
            title = f"Step {state}: Greedy Approach (Pair {pair_idx + 1})"
            explanation = "GREEDY ALGORITHM: This method just looks at the list on the left, grabs the two closest students it can find, and pairs them up right away."
            p = get_paired_pos(g_pairs, g_solo, step_limit=state)
            for name, pos in p.items():
                desks[name].target_x, desks[name].target_y = pos
                desks[name].color = HIGHLIGHT
            logs = get_math_breakdown(s1, s2, dist)

        elif state == len(g_pairs) + 1:
            title = f"Step {state}: Greedy Approach Completed"
            explanation = "Greedy is done! It was super fast. But since it just grabbed the best pairs one by one, did it leave some students with really bad matches at the end?"
            p = get_paired_pos(g_pairs, g_solo, step_limit=99)
            for name, pos in p.items():
                desks[name].target_x, desks[name].target_y = pos
                desks[name].color = HIGHLIGHT
            if g_solo: desks[g_solo['Name']].color = SOLO_COLOR
            logs = ["GREEDY COMPLETED", "-"*40, f"TOTAL DISTANCE: {sum(d for _,_,d in g_pairs):.2f}"]

        elif state == len(g_pairs) + 2:
            title = f"Step {state}: Brute Force Search"
            explanation = "BRUTE FORCE: Instead of guessing, this method checks every single possible seating chart to find the absolute best overall setup for the whole class."
            logs = ["Checking all layouts...", "Math: O(n!) Factorial time", "Comparing total scores..."]

        elif state == len(g_pairs) + 3:
            title = f"Step {state}: Optimal Layout Found"
            explanation = "Brute Force is done! It took longer to check every combination, but we found the best possible layout for the classroom."
            p = get_paired_pos(bf_pairs, bf_solo, step_limit=99)
            for name, pos in p.items():
                desks[name].target_x, desks[name].target_y = pos
                desks[name].color = OPTIMAL_COLOR
            if bf_solo: desks[bf_solo['Name']].color = SOLO_COLOR
            logs = ["BRUTE FORCE COMPLETED", "-"*40, f"TOTAL DISTANCE: {sum(d for _,_,d in bf_pairs):.2f}"]

        elif state == len(g_pairs) + 4:
            title = f"Step {state}: Conclusion & Comparison"
            explanation = "Takeaway: Greedy is fast but can mess up the overall class score by being selfish early on. Brute Force breaks up early 'perfect' pairs to make sure the whole class gets a fairer match."
            p = get_paired_pos(bf_pairs, bf_solo, step_limit=99)
            for name, pos in p.items():
                desks[name].target_x, desks[name].target_y = pos
                desks[name].color = OPTIMAL_COLOR
            if bf_solo: desks[bf_solo['Name']].color = SOLO_COLOR
            logs = ["METRICS COMPARISON", "-"*40, 
                    f"Greedy Total: {sum(d for _,_,d in g_pairs):.2f}", 
                    f"Brute Force Total: {sum(d for _,_,d in bf_pairs):.2f}"]
            
        # Draw Left Reference Panel
        panel_rect = pygame.Rect(25, 95, 235, 490)
        pygame.draw.rect(screen, PANEL_BG, panel_rect, border_radius=12)
        pygame.draw.rect(screen, DESK_BORDER, panel_rect, width=1, border_radius=12)
        
        header_surf = header_font.render(f"ALL COMBINATIONS", True, TEXT_DARK)
        screen.blit(header_surf, (40, 110))
        pygame.draw.line(screen, DESK_BORDER, (25, 140), (260, 140), 1)
        
        y_ref = 150
        for i, (p1, p2, dist) in enumerate(all_combinations):
            if i >= 16:
                screen.blit(stat_font.render(f"...and {len(all_combinations) - 16} more", True, TEXT_LIGHT), (40, y_ref))
                break
            color = HIGHLIGHT if state > 0 and state <= len(g_pairs) and dist == g_pairs[0][2] else TEXT_LIGHT
            screen.blit(math_font.render(f"{p1} & {p2} = {dist:.1f}", True, color), (40, y_ref))
            y_ref += 25

        # Draw Desks
        for desk in desks.values():
            desk.update_animation()
            desk.draw(screen, name_font, stat_font)

        screen.blit(title_font.render(title, True, TEXT_DARK), (280, 40))
        nav_text = teach_font.render("Use LEFT/RIGHT ARROWS to navigate  |  ESC to return to Menu", True, TEXT_LIGHT)
        screen.blit(nav_text, (280, 660))
        
        sidebar_rect = pygame.Rect(1000, 0, 400, HEIGHT)
        pygame.draw.rect(screen, SIDEBAR_COLOR, sidebar_rect)
        
        exp_header = header_font.render("EXPLANATION", True, (255, 255, 255))
        screen.blit(exp_header, (1040, 30))
        pygame.draw.line(screen, (88, 28, 135), (1040, 55), (1360, 55), 1)
        render_multiline_text(screen, explanation, 1040, 75, teach_font, PANEL_BG, 320, 24)

        log_header = header_font.render("ALGORITHM TRACE", True, (255, 255, 255))
        screen.blit(log_header, (1040, 240))
        pygame.draw.line(screen, HIGHLIGHT, (1040, 265), (1360, 265), 2)
        
        y_off = 285
        for line in logs:
            c = OPTIMAL_COLOR if "Total:" in line or "COMPARISON" in line else (HIGHLIGHT if "GREEDY" in line else TEXT_MUTED)
            if "CALCULATING" in line or line.startswith("="): c = (255, 255, 255)
            screen.blit(math_font.render(line, True, c), (1040, y_off))
            y_off += 24 

        pygame.display.flip()
        clock.tick(60)

# ==============================================================================
# MODE 2: TIME COMPLEXITY BENCHMARKS
# ==============================================================================
def draw_benchmark_graph(screen, font, title_font, benchmark_data, current_state):
    n_vals, g_times, b_times = benchmark_data
    graph_rect = pygame.Rect(60, 130, 880, 470)
    
    # Draw Graph Container
    pygame.draw.rect(screen, (255, 255, 255), graph_rect, border_radius=16)
    pygame.draw.rect(screen, DESK_BORDER, graph_rect, width=1, border_radius=16)
    
    screen.blit(title_font.render("Execution Time Scaling Analysis", True, TEXT_DARK), (90, 155))
    screen.blit(font.render("Time (ms)", True, TEXT_LIGHT), (70, 230))
    
    screen.blit(font.render("Classroom Size - Students (N)", True, TEXT_LIGHT), (400, 565))

    # Grid Lines
    for i in range(1, 6):
        y_line = 540 - (i * 65)
        pygame.draw.line(screen, PANEL_BG, (120, y_line), (880, y_line), 1)
        
    # --- FIX: Opaque Legend Box to prevent lines drawing over the text ---
    legend_rect = pygame.Rect(720, 150, 200, 75)
    pygame.draw.rect(screen, (255, 255, 255), legend_rect, border_radius=8)
    pygame.draw.rect(screen, DESK_BORDER, legend_rect, width=1, border_radius=8)

    pygame.draw.line(screen, HIGHLIGHT, (735, 172), (765, 172), 3)
    screen.blit(font.render("Greedy O(N²)", True, TEXT_DARK), (780, 162))
    pygame.draw.line(screen, OPTIMAL_COLOR, (735, 202), (765, 202), 3)
    screen.blit(font.render("Brute Force O(N!)", True, TEXT_DARK), (780, 192))

    max_time = max(max(b_times[:4]), 0.1) 
    
    def scale_pt(n, t):
        x = 120 + ((n - 4) / 60) * 760 
        y = 540 - (t / max_time) * 310 
        return (x, y)

    points_to_draw = min(current_state, len(n_vals))
    for i in range(points_to_draw - 1):
        # Plot Greedy
        p1_g, p2_g = scale_pt(n_vals[i], g_times[i]), scale_pt(n_vals[i+1], g_times[i+1])
        pygame.draw.line(screen, HIGHLIGHT, p1_g, p2_g, 4)
        pygame.draw.circle(screen, HIGHLIGHT, (int(p1_g[0]), int(p1_g[1])), 6)
        pygame.draw.circle(screen, HIGHLIGHT, (int(p2_g[0]), int(p2_g[1])), 6)
        
        # Plot Brute Force
        if n_vals[i+1] <= 12:
            p1_b, p2_b = scale_pt(n_vals[i], b_times[i]), scale_pt(n_vals[i+1], b_times[i+1])
            pygame.draw.line(screen, OPTIMAL_COLOR, p1_b, p2_b, 4)
            pygame.draw.circle(screen, OPTIMAL_COLOR, (int(p1_b[0]), int(p1_b[1])), 6)
            pygame.draw.circle(screen, OPTIMAL_COLOR, (int(p2_b[0]), int(p2_b[1])), 6)
        elif n_vals[i+1] == 16 and current_state >= 5:
            warn_pt = scale_pt(16, max_time)
            pygame.draw.circle(screen, DANGER_COLOR, (int(warn_pt[0]), int(warn_pt[1])), 8)
            warn_text = title_font.render("TIMEOUT OVERLOAD", True, DANGER_COLOR)
            screen.blit(warn_text, (warn_pt[0] - 80, warn_pt[1] - 40))

def run_benchmark_mode():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("CSC645: Time Complexity Lab")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("segoe ui", 26, bold=True)
    header_font = pygame.font.SysFont("segoe ui", 15, bold=True)
    teach_font = pygame.font.SysFont("segoe ui", 15)
    math_font = pygame.font.SysFont("consolas", 14)

    # Pre-generate mock scaling data
    n_vals = [4, 8, 10, 12, 16, 32, 64]
    g_times, b_times = [], []
    for n in n_vals:
        data = [{'ID': str(i), 'Name': f'S{i}', 'Mathematics': random.randint(40,100), 
                 'Biology': random.randint(40,100), 'Physics': random.randint(40,100), 
                 'Chemistry': random.randint(40,100)} for i in range(n)]
        
        start = time.perf_counter(); greedy_pairing(data); g_times.append((time.perf_counter() - start) * 1000)
        
        if n <= 12:
            start = time.perf_counter(); brute_force_pairing(data); b_times.append((time.perf_counter() - start) * 1000)
        else:
            b_times.append(-1) 

    state, max_states = 0, len(n_vals) + 1
    
    running = True
    while running:
        screen.fill(BG_COLOR)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_RIGHT, pygame.K_SPACE]: state = min(state + 1, max_states)
                elif event.key == pygame.K_LEFT: state = max(state - 1, 0)
                elif event.key == pygame.K_ESCAPE: return 

        title, explanation, logs = "", "", ["BENCHMARK RESULTS", "-"*40]

        if state == 0:
            title = "Step 0: Initializing Benchmark"
            explanation = "Let's see how fast these algorithms really are. We'll give them bigger and bigger classrooms and time how long they take."
            logs.append("Ready... Press RIGHT ARROW.")
            
        elif 0 < state <= len(n_vals):
            n = n_vals[state - 1]
            title = f"Step {state}: Testing Layouts for N = {n}"
            
            if n <= 8: explanation = f"With {n} students, both methods finish in the blink of an eye."
            elif n == 12: explanation = f"At {n} students, Brute Force is slowing down a lot. It has to check way too many combinations (12!)."
            elif n >= 16: explanation = f"UH OH: At {n} students, Brute Force basically crashes. There are too many combinations to check in a human lifetime. Greedy still finishes instantly though!"
                
            for i in range(state):
                logs.append(f"N = {n_vals[i]} Students:")
                logs.append(f"  Greedy: {g_times[i]:.4f}ms")
                if b_times[i] != -1: logs.append(f"  Brute Force : {b_times[i]:.4f}ms")
                else: logs.append(f"  Brute Force : CRASH / TOO SLOW")
                logs.append("")
                
        elif state == max_states:
            title = f"Step {state}: Final Analysis"
            explanation = "Final Thoughts: Greedy is super fast and works great for big classes. Brute Force checks way too many things to be useful for real classrooms (anything over 15 students is just too slow)."
            for i in range(len(n_vals)):
                g_time = f"{g_times[i]:.2f}ms"
                b_time = f"{b_times[i]:.2f}ms" if b_times[i] != -1 else "TIMEOUT"
                logs.append(f"N={n_vals[i]:<2} | Grdy: {g_time:<8} | BF: {b_time}")
            logs.extend(["-"*40, "-> Brute Force is just too slow.", "-> Greedy gets the job done fast."])

        screen.blit(title_font.render(title, True, TEXT_DARK), (60, 40))
        draw_benchmark_graph(screen, teach_font, title_font, (n_vals, g_times, b_times), state)
        nav_text = teach_font.render("Use LEFT/RIGHT ARROWS to navigate  |  ESC to return to Menu", True, TEXT_LIGHT)
        screen.blit(nav_text, (60, 660))

        sidebar_rect = pygame.Rect(1000, 0, 400, HEIGHT)
        pygame.draw.rect(screen, SIDEBAR_COLOR, sidebar_rect)
        
        screen.blit(header_font.render("EXPLANATION", True, (255, 255, 255)), (1040, 30))
        pygame.draw.line(screen, (88, 28, 135), (1040, 55), (1360, 55), 1)
        render_multiline_text(screen, explanation, 1040, 75, teach_font, PANEL_BG, 320, 24)

        screen.blit(header_font.render("LIVE DATA TRACE", True, (255, 255, 255)), (1040, 240))
        pygame.draw.line(screen, HIGHLIGHT, (1040, 265), (1360, 265), 2)
        
        max_lines = 19
        if len(logs) > max_lines:
            visible_logs = logs[0:2] + ["..."] + logs[-(max_lines-3):]
        else:
            visible_logs = logs

        y_off = 285
        for line in visible_logs:
            c = DANGER_COLOR if "TIMEOUT" in line or "CRASH" in line else (
                (255, 255, 255) if "|" in line else (
                OPTIMAL_COLOR if "Brute Force" in line else (
                HIGHLIGHT if "Greedy" in line else TEXT_MUTED)))
            
            if "BENCHMARK" in line or line.startswith("-"): c = (255, 255, 255)
            
            screen.blit(math_font.render(line, True, c), (1040, y_off))
            y_off += 20

        pygame.display.flip()
        clock.tick(60)

# ==============================================================================
# SLEEK MODERN MAIN MENU
# ==============================================================================
def draw_modern_button(screen, rect, text, font, is_hovered):
    color = (255, 255, 255)
    border = HIGHLIGHT if is_hovered else DESK_BORDER
    
    if is_hovered:
        shadow_rect = rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(screen, DESK_SHADOW, shadow_rect, border_radius=12)
        rect.y -= 2 
        
    pygame.draw.rect(screen, color, rect, border_radius=12)
    pygame.draw.rect(screen, border, rect, width=2, border_radius=12)
    
    text_color = HIGHLIGHT if is_hovered else TEXT_DARK
    text_surf = font.render(text, True, text_color)
    screen.blit(text_surf, text_surf.get_rect(center=rect.center))
    
    if is_hovered: rect.y += 2 

def run_main_menu():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("CSC645: Classroom Pairing System")
    clock = pygame.time.Clock()
    
    title_font = pygame.font.SysFont("segoe ui", 42, bold=True)
    subtitle_font = pygame.font.SysFont("segoe ui", 18)
    btn_font = pygame.font.SysFont("segoe ui", 18, bold=True)

    btn_w, btn_h = 440, 65
    center_x = (WIDTH // 2) - (btn_w // 2)
    
    btn_even = pygame.Rect(center_x, 260, btn_w, btn_h)
    btn_odd = pygame.Rect(center_x, 345, btn_w, btn_h)
    btn_bench = pygame.Rect(center_x, 430, btn_w, btn_h)
    btn_quit = pygame.Rect(center_x, 515, btn_w, btn_h)

    while True:
        screen.fill(BG_COLOR)
        mouse_pos = pygame.mouse.get_pos()
        
        title_surf = title_font.render("CSC645: Algorithm Visualizer", True, TEXT_DARK)
        screen.blit(title_surf, title_surf.get_rect(center=(WIDTH//2, 130)))
        
        sub_surf = subtitle_font.render("Classroom Pairing System & Benchmarking Suite", True, TEXT_LIGHT)
        screen.blit(sub_surf, sub_surf.get_rect(center=(WIDTH//2, 180)))

        draw_modern_button(screen, btn_even, "1. Even Dataset (students.csv)", btn_font, btn_even.collidepoint(mouse_pos))
        draw_modern_button(screen, btn_odd, "2. Odd Dataset (students_odd.csv)", btn_font, btn_odd.collidepoint(mouse_pos))
        draw_modern_button(screen, btn_bench, "3. Run Time Complexity Benchmarks", btn_font, btn_bench.collidepoint(mouse_pos))
        draw_modern_button(screen, btn_quit, "4. Exit Application", btn_font, btn_quit.collidepoint(mouse_pos))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_even.collidepoint(mouse_pos): return "even"
                elif btn_odd.collidepoint(mouse_pos): return "odd"
                elif btn_bench.collidepoint(mouse_pos): return "bench"
                elif btn_quit.collidepoint(mouse_pos): pygame.quit(); sys.exit()

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    while True:
        mode = run_main_menu()
        if mode == "even": run_solution_mode('students.csv')
        elif mode == "odd": run_solution_mode('students_odd.csv')
        elif mode == "bench": run_benchmark_mode()