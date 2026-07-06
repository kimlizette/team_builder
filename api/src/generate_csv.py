import csv

# Generation 3 Type Effectiveness Matrix (Offensive Multipliers)
# Dictionary structure: Attacking Type -> {Defending Type: Multiplier}
# If a defending type is not explicitly listed, the multiplier defaults to 1.0
type_chart = {
    'normal': {'rock': 0.5, 'ghost': 0.0, 'steel': 0.5},
    'fire': {'fire': 0.5, 'water': 0.5, 'grass': 2.0, 'ice': 2.0, 'bug': 2.0, 'rock': 0.5, 'dragon': 0.5, 'steel': 2.0},
    'water': {'fire': 2.0, 'water': 0.5, 'grass': 0.5, 'ground': 2.0, 'rock': 2.0, 'dragon': 0.5},
    'electric': {'water': 2.0, 'electric': 0.5, 'grass': 0.5, 'ground': 0.0, 'flying': 2.0, 'dragon': 0.5},
    'grass': {'fire': 0.5, 'water': 2.0, 'grass': 0.5, 'poison': 0.5, 'ground': 2.0, 'flying': 0.5, 'bug': 0.5, 'rock': 2.0, 'dragon': 0.5, 'steel': 0.5},
    'ice': {'fire': 0.5, 'water': 0.5, 'grass': 2.0, 'ice': 0.5, 'ground': 2.0, 'flying': 2.0, 'dragon': 2.0, 'steel': 0.5},
    'fight': {'normal': 2.0, 'ice': 2.0, 'poison': 0.5, 'flying': 0.5, 'psychic': 0.5, 'bug': 0.5, 'rock': 2.0, 'ghost': 0.0, 'dark': 2.0, 'steel': 2.0},
    'poison': {'grass': 2.0, 'poison': 0.5, 'ground': 0.5, 'rock': 0.5, 'ghost': 0.5, 'steel': 0.0},
    'ground': {'fire': 2.0, 'electric': 2.0, 'grass': 0.5, 'poison': 2.0, 'flying': 0.0, 'bug': 0.5, 'rock': 2.0, 'steel': 2.0},
    'flying': {'electric': 0.5, 'grass': 2.0, 'fight': 2.0, 'bug': 2.0, 'rock': 0.5, 'steel': 0.5},
    'psychic': {'fight': 2.0, 'poison': 2.0, 'psychic': 0.5, 'dark': 0.0, 'steel': 0.5},
    'bug': {'fire': 0.5, 'grass': 2.0, 'fight': 0.5, 'poison': 0.5, 'flying': 0.5, 'psychic': 2.0, 'ghost': 0.5, 'dark': 2.0, 'steel': 0.5},
    'rock': {'fire': 2.0, 'ice': 2.0, 'fight': 0.5, 'ground': 0.5, 'flying': 2.0, 'bug': 2.0, 'steel': 0.5},
    'ghost': {'normal': 0.0, 'psychic': 2.0, 'ghost': 2.0, 'dark': 0.5, 'steel': 0.5},
    'dragon': {'dragon': 2.0, 'steel': 0.5},
    'dark': {'fight': 0.5, 'psychic': 2.0, 'ghost': 2.0, 'dark': 0.5, 'steel': 0.5},
    'steel': {'fire': 0.5, 'water': 0.5, 'electric': 0.5, 'ice': 2.0, 'rock': 2.0, 'steel': 0.5}
}

# The 17 types represented in the Gen 3 data
types_list = [
    'bug', 'dark', 'dragon', 'electric', 'fight', 'fire', 'flying', 
    'ghost', 'grass', 'ground', 'ice', 'normal', 'poison', 'psychic', 
    'rock', 'steel', 'water'
]

input_filename = '../storage/pokemon_clean.csv'
output_filename = '../storage/pokemon_nn_dataset.csv'

def main():
    try:
        with open(input_filename, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            
            # Create new column headers ONLY for attacks (defenses are already in the original CSV as against_X)
            fieldnames = list(reader.fieldnames) + [f'attacks_{t}' for t in types_list]
            
            with open(output_filename, 'w', encoding='utf-8', newline='') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for row in reader:
                    # Clean the type strings to match our dictionary keys
                    t1 = row.get('type1', '').strip().lower()
                    t2 = row.get('type2', '').strip().lower()
                    
                    for target_type in types_list:
                        # 1. Get the multiplier if the Pokemon uses its primary type
                        mult1 = 1.0
                        if t1 in type_chart and target_type in type_chart[t1]:
                            mult1 = type_chart[t1][target_type]
                        elif t1 == '':
                            mult1 = 0.0 # Safety fallback
                        
                        # 2. Get the multiplier if the Pokemon uses its secondary type
                        mult2 = 0.0
                        if t2:
                            mult2 = 1.0
                            if t2 in type_chart and target_type in type_chart[t2]:
                                mult2 = type_chart[t2][target_type]
                                
                        # 3. The Pokemon will use whichever move is more effective
                        # Assign the highest multiplier to the column
                        row[f'attacks_{target_type}'] = max(mult1, mult2)
                    
                    writer.writerow(row)
                    
        print(f"Success! The Neural Network dataset has been saved to: {output_filename}")
        
    except FileNotFoundError:
        print(f"Error: Could not find '{input_filename}'. Please ensure the file is in the same folder as this script.")

if __name__ == "__main__":
    main()