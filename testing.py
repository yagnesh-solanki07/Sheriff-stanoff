import random
from db import save_spin, close

reel_1 = [
    "Wild","Wild","H1","H1","H2","H2","M1","M1","M2","M2","M3","M3",
    "A","A","A","K","K","K","Q","Q","Q","Q","J","J","J","J",
    "10","10","10","10","9","9","Scatter","Scatter"
]

reel_2 = [
    "Wild","Wild","H1","H2","M1","M1","M2","M2","M2","M3","M3","M3",
    "A","A","A","K","K","K","K","Q","Q","Q","J","J","J",
    "10","10","10","10","9","9","9"
]

reel_3 = [
    "Wild","Wild","H1","H2","M1","M1","M2","M2","M2","M3","M3","M3",
    "A","A","A","K","K","K","Q","Q","Q","Q","J","J","J","J",
    "10","10","10","10","9","9","9","9","Scatter","Scatter"
]

reel_4 = [
    "Wild","H1","H2","M1","M1","M2","M2","M3","M3","M3",
    "A","A","A","K","K","K","Q","Q","Q","Q",
    "J","J","J","10","10","10","10","9","9","9"
]

reel_5 = [
    "Wild","H1","H1","H2","H2",
    "M1","M1","M1","M1","M1",
    "M2","M2","M3","M3","M3",
    "A","A","K","K","K",
    "Q","Q","Q","Q","J","J","J","J",
    "10","10","10","10","9","9","9","Scatter","Scatter"
]

paylines = [
    [1,1,1,1,1],[0,0,0,0,0],[2,2,2,2,2],
    [0,1,2,1,0],[2,1,0,1,2],
    [0,0,1,2,2],[2,2,1,0,0],
    [1,0,1,2,1],[1,2,1,2,1],
    [0,1,1,1,2],[2,1,1,1,0],
    [1,0,0,1,2],[1,2,2,1,0],
    [1,1,0,1,2],[1,1,2,1,0],
    [0,0,1,2,1],[2,2,1,0,1],
    [1,0,1,2,2],[1,2,1,0,0],
    [0,0,0,1,2],
]

paytable = {
    "Wild": {2: 10, 3: 200, 4: 2000, 5: 10000},
    "H1": {2: 2, 3: 25, 4: 100, 5: 750},
    "H2": {2: 2, 3: 25, 4: 100, 5: 750},
    "M1": {3: 15, 4: 100, 5: 400},
    "M2": {3: 10, 4: 75, 5: 250},
    "M3": {3: 10, 4: 50, 5: 250},
    "A":  {3: 10, 4: 50, 5: 125},
    "K":  {3: 10, 4: 50, 5: 100},
    "Q":  {3: 5,  4: 25, 5: 100},
    "J":  {3: 5,  4: 25, 5: 100},
    "10": {3: 5,  4: 25, 5: 100},
    "9":  {2: 2,  3: 5,  4: 25, 5: 100},
}


reels = [reel_1, reel_2, reel_3, reel_4, reel_5]

# TOTAL_SPINS = 100000
TOTAL_SPINS = 1000000
TOTAL_BET = 20
TOTAL_LINES = 20
line_bet = TOTAL_BET / TOTAL_LINES
spins_played = 1

# RTP TRACKING
total_bet_amount = 0
total_win_amount = 0

# ADDED: FREE SPIN COUNTER
free_spins_remaining = 0

# SPIN LOOP
while spins_played <= TOTAL_SPINS:

    # print(f"\n{spins_played}")

    # ADDED: detect free spin
    is_free_spin = free_spins_remaining > 0

    grid = []
    for reel in reels:
        column = [random.choice(reel) for _ in range(3)]
        grid.append(column)

    # for row in range(3):
        # print(grid[0][row], grid[1][row], grid[2][row], grid[3][row], grid[4][row])

    scatter_count = 0
    for column in grid:
        for symbol in column:
            if symbol == "Scatter":
                scatter_count += 1

    scatter_win = 0
    free_spins_triggered = False

    # MODIFIED SCATTER LOGIC (ONLY CHANGE)
    if not is_free_spin:
        # NORMAL SPIN
        if scatter_count >= 3:
            free_spins_remaining += 3
            free_spins_triggered = True
            scatter_win = 0
        elif scatter_count == 2:
            scatter_win = TOTAL_BET * 2
    else:
        # FREE SPIN
        if scatter_count == 2:
            scatter_win = TOTAL_BET * 2
        elif scatter_count == 3:
            scatter_win = TOTAL_BET * 5
        elif scatter_count == 4:
            scatter_win = TOTAL_BET * 20
        elif scatter_count >= 5:
            scatter_win = TOTAL_BET * 100

    total_line_win = 0

    for line_index, line in enumerate(paylines, 1):
        symbols_on_line = []

        for reel_index in range(5):
            row_index = line[reel_index]
            symbols_on_line.append(grid[reel_index][row_index])

        best_line_win = 0

        for base_symbol in paytable:

            match_count = 0
            for symbol in symbols_on_line:
                if symbol == base_symbol or symbol == "Wild":
                    match_count += 1
                else:
                    break

            if match_count in paytable[base_symbol]:
                win = paytable[base_symbol][match_count] * line_bet
                if win > best_line_win:
                    best_line_win = win

        line_win = best_line_win
        

        if line_win > 0:
            total_line_win += line_win
            # print(f"Payline {line_index} WIN:", line_win)

    total_spin_win = total_line_win + scatter_win

    # BET ONLY FOR NORMAL SPINS
    if not is_free_spin:
        total_bet_amount += TOTAL_BET

    total_win_amount += total_spin_win
    rtp = (total_win_amount / total_bet_amount) * 100

    # CONSUME FREE SPIN
    if is_free_spin:
        free_spins_remaining -= 1
        
    save_spin(
        spins_played,
        is_free_spin,
        grid,
        scatter_count,
        scatter_win,
        total_line_win,
        total_spin_win,
        rtp
    )

    # print("TOTAL LINE WIN:", total_line_win)
    # print("SCATTER COUNT:", scatter_count)
    # print("SCATTER WIN:", scatter_win)
    # print("TOTAL SPIN WIN:", total_spin_win)
    # print("CUMULATIVE RTP %:", round(rtp, 2))
    # print("FREE SPINS REMAINING:", free_spins_remaining)
    spins_played += 1 
close()