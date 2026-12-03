import random
import matplotlib.pyplot as plt


def calculate_fitness(candidate):
    total_weight = 0
    total_value = 0
    for i in range(len(candidate)):
        total_weight += candidate[i] * items[i][0]
        total_value += candidate[i] * items[i][1]
    if total_weight > max_weight:
        return 0
    else:
        return total_value


def init_population(population_size, chromose_size, allel):
    population= []
    for _ in range(population_size):
        candidate = []
        for _ in range(chromose_size):
            candidate.append(random.choice(allel))
        population.append(candidate)
    return population


def select_k_individual_wheel(population, scores, k):
    if sum(scores) == 0:
        return random.choices(population, k=k)
    selected = random.choices(population, weights=scores, k=k)
    return selected


def crossover_two_points(parent1, parent2):
    crossover_points = list((random.randint(1, len(parent1)-1), random.randint(1, len(parent1)-1)))
    if crossover_points[0] > crossover_points[1]:
        temp = crossover_points[0]
        crossover_points[0]= crossover_points[1]
        crossover_points[1]= temp
    child1 = parent1[0:crossover_points[0]]+parent2[crossover_points[0]:crossover_points[1]]+parent1[crossover_points[1]:]
    child2 = parent2[0:crossover_points[0]]+parent1[crossover_points[0]:crossover_points[1]]+parent2[crossover_points[1]:]
    return child1, child2

def mutate(candidate, mutation_rate, allel):
    chance = random.random()
    if chance <= mutation_rate:
        mutation_point = random.randint(0, len(candidate)-1)
        old = candidate[mutation_point]
        success = False
        while not success:
            candidate[mutation_point] = random.choice(allel)
            if old != candidate[mutation_point]:
                success = True
    return candidate

def get_best(population, scores):
    max_value = max(scores)
    max_index = scores.index(max_value)
    return population[max_index], max_value, max_index


def selection_k_elite(population, scores, k):
    new_population = []
    for i in range(k):
        candidate, _, index = get_best(population, scores)
        new_population.append(candidate)
        del population[index]
        del scores[index]
    return new_population
items = [
    [2000, 4],   # ablakcsere
    [1500, 2],   # ajtocsere
    [7000, 7],   # tetocsere
    [800, 10],   # tetoteri szigeteles
    [1100, 10],  # belteri festes
    [3000, 10],  # butorok
    [2000, 4],   # elektronikai eszkozok
    [1000, 1],   # jarda terkovezese
    [1500, 3],   # garazs epitese
    [300, 3],    # kapu javitasa
    [2200, 8],   # futes korszerusitese
    [500, 1],    # fuvesites
    [1500, 10],  # jarolapozas
    [200, 10],   # villanyhalozat ellenorzese
    [1500, 1],   # konyha bovitese
    [600, 10],   # gipszkartonozas
    [3200, 3]    # kulso szigeteles
]  # koltseg, fontossag(1-10)

names = ["Ablakcsere", "Ajtocsere", "Tetocsere", "Tetoteri szigeteles",
         "Belteri festes", "Butorok", "Elektronikai eszkozok",
         "Jarda terkovezese", "Garazs epitese", "Kapu javitasa",
         "Futes korszersitese", "Fuvesites", "Jarolapozas",
         "Villanyhalozat ellenorzese", "Konyha bovitese", "Gipszkartonozas",
         "Kulso szigeteles"]

print("Elerheto munkak:", items)

[print("Az", index, "indexu munka:", names[index], "| koltsege:", item[0], "ezer Ft | fontossaga:", item[1]) for index, item in enumerate(items)]

max_weight = 13000
population_size = 50
chromosome_size = len(items)
mutation_rate = 0.2
generation = 1000
allel = [0,1]
runs = 20


def genetic_algorithm(population_size, mutation_rate, printing):
    population = init_population(population_size, chromosome_size, allel)
    fitness = []
    for candidate in population:
        fitness.append(calculate_fitness(candidate))
    if printing:
        print(population)
        print(fitness)

    best_history = [max(fitness)]
    avg_history = [sum(fitness) / len(fitness)]

    for i in range(generation):
        new_population = []
        parents = select_k_individual_wheel(population, fitness, 2)
        parent1, parent2 = parents[0], parents[1]
        child1, child2 = crossover_two_points(parent1, parent2)
        child1 = mutate(child1, mutation_rate, allel)
        child2 = mutate(child2, mutation_rate, allel)
        new_population.extend(selection_k_elite(population, fitness, 3))
        new_population.append(child1)
        new_population.append(child2)
        new_population.extend(select_k_individual_wheel(population, fitness, population_size - 5))
        population = new_population
        fitness = []
        for candidate in population:
            fitness.append(calculate_fitness(candidate))

        best_history.append(max(fitness))
        avg_history.append(sum(fitness) / len(fitness))

        if printing and i % 100 == 0:
            print("Az",i,". generacioban a legjobb megoldas", get_best(population, fitness))

    return get_best(population, fitness), best_history, avg_history


def experiment(population_size, mutation_rate):
    
    results = []
    histories = []
    for run in range(runs):
        random.seed(run)
        best, best_history, _ = genetic_algorithm(population_size, mutation_rate, False)
        results.append(best[1])
        histories.append(best_history)

    
    avg_curve = []
    for g in range(generation + 1):
        total = 0
        for history in histories:
            total += history[g]
        avg_curve.append(total / runs)

    print("populacio:", population_size, "| mutacios rata:", mutation_rate,
          "| atlag:", round(sum(results) / runs, 2), "| legjobb:", max(results),
          "| legrosszabb:", min(results))
    return avg_curve



random.seed(1)
best, best_history, avg_history = genetic_algorithm(population_size, mutation_rate, True)

print("A legjobb megoldas")
print(best)
total_weight = 0
for i in range(len(best[0])):
    if best[0][i] == 1:
        print("  -", names[i])
        total_weight += items[i][0]
print("Osszkoltseg:", total_weight / 1000, "millio Ft")
print("Osszes fontossag:", best[1])

plt.figure(figsize=(5, 3.4))
plt.plot(best_history, label="legjobb fitnesz")
plt.plot(avg_history, label="atlagos fitnesz")
plt.xlabel("Generacio")
plt.ylabel("Fitnesz (osszes fontossag)")
plt.legend()
plt.tight_layout()
plt.savefig("abra1_egy_futas.png", dpi=300)

print("\nKulonbozo populaciomeretek,", runs, "futas / beallitas:")
plt.figure(figsize=(5, 3.4))
population_sizes = [10, 20, 50, 100]
for i in range(len(population_sizes)):
    curve = experiment(population_sizes[i], 0.2)
    plt.plot(curve, label="populacio: " + str(population_sizes[i]))
plt.xlabel("Generacio")
plt.ylabel("Legjobb fitnesz (" + str(runs) + " futas atlaga)")
plt.legend()
plt.tight_layout()
plt.savefig("abra2_populacio.png", dpi=300)

print("\nKulonbozo mutacios ratak,", runs, "futas / beallitas:")
plt.figure(figsize=(5, 3.4))
mutation_rates = [0.0, 0.1, 0.2, 0.5, 1.0]
for i in range(len(mutation_rates)):
    curve = experiment(50, mutation_rates[i])
    plt.plot(curve, label="mutacios rata: " + str(mutation_rates[i]))
plt.xlabel("Generacio")
plt.ylabel("Legjobb fitnesz (" + str(runs) + " futas atlaga)")
plt.legend()
plt.tight_layout()
plt.savefig("abra3_mutacio.png", dpi=300)

plt.show()
