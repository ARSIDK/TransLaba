import numpy as np

def transport_problem(costs, supply, demand):
    print("трансп. з через потенциалы")
    
    costs = np.array(costs)
    supply = np.array(supply)
    demand = np.array(demand)
    
    print("\n сбалансированность")
    total_supply = np.sum(supply)
    total_demand = np.sum(demand)
    print(f"Общие запасы: {total_supply}")
    print(f"Общие потребности: {total_demand}")
    
    if total_supply == total_demand:
        print(" Задача сбалансирована")
    else:
        print(" Задача не сбалансирована")
        return None
    
    print("\nначальный план:")
    
    def northwest_corner(supply, demand):
        "Метод северо-западного угла"
        m, n = len(supply), len(demand)
        plan = np.zeros((m, n), dtype=int)
        i, j = 0, 0
        s = supply.copy()
        d = demand.copy()
        
        while i < m and j < n:
            amount = min(s[i], d[j])
            plan[i, j] = amount
            s[i] -= amount
            d[j] -= amount
            
            if s[i] == 0:
                i += 1
            else:
                j += 1
                
        return plan
    
    def minimal_cost(costs, supply, demand):
        "Метод наименьшей стоимости"
        m, n = costs.shape
        plan = np.zeros((m, n), dtype=int)
        s = supply.copy()  
        d = demand.copy()  
        
        while np.any(s > 0) and np.any(d > 0):
            min_cost = np.inf
            min_i, min_j = -1, -1
            
            for i in range(m):
                for j in range(n):
                    if costs[i, j] < min_cost and s[i] > 0 and d[j] > 0:
                        min_cost = costs[i, j]
                        min_i, min_j = i, j
            
            if min_i == -1:
                break
                
            amount = min(s[min_i], d[min_j])
            plan[min_i, min_j] = amount
            s[min_i] -= amount
            d[min_j] -= amount
            
        return plan
    
    plan_nw = northwest_corner(supply, demand)
    plan_mc = minimal_cost(costs, supply, demand)
    
    def calculate_cost(plan, costs):
        """Вычисление общей стоимости"""
        return np.sum(plan * costs)
    
    cost_nw = calculate_cost(plan_nw, costs)
    cost_mc = calculate_cost(plan_mc, costs)
    
    print("Метод северо-западного угла:")
    print(plan_nw)
    print(f"Стоимость: {cost_nw}")
    
    print("\nМетод наименьшей стоимости:")
    print(plan_mc)
    print(f"Стоимость: {cost_mc}")
    
    if cost_mc <= cost_nw:
        current_plan = plan_mc.copy()
        print(f"\n Выбран план методом наименьшей стоимости: {cost_mc}")
    else:
        current_plan = plan_nw.copy()
        print(f"\n Выбран план методом северо-западного угла: {cost_nw}")
    

    print("\n метод потенциалов:")
    
    def calculate_potentials(plan, costs):
        """Вычисление потенциалов"""
        m, n = plan.shape
        u = np.full(m, np.nan)
        v = np.full(n, np.nan)

        u[0] = 0
        
        changed = True
        iterations = 0
        while changed and iterations < 100:
            changed = False
            iterations += 1
            for i in range(m):
                for j in range(n):
                    if plan[i, j] > 0:  
                        if not np.isnan(u[i]) and np.isnan(v[j]):
                            v[j] = costs[i, j] - u[i]
                            changed = True
                        elif not np.isnan(v[j]) and np.isnan(u[i]):
                            u[i] = costs[i, j] - v[j]
                            changed = True
        return u, v
    
    def check_optimality(plan, costs, u, v):
        """Проверка оптимальности и нахождение оценок"""
        m, n = costs.shape
        deltas = np.zeros((m, n))
        max_delta = -np.inf
        max_i, max_j = -1, -1
        
        for i in range(m):
            for j in range(n):
                if plan[i, j] == 0:  
                    delta = u[i] + v[j] - costs[i, j]
                    deltas[i, j] = delta
                    if delta > max_delta:
                        max_delta = delta
                        max_i, max_j = i, j
        
        return deltas, max_delta, max_i, max_j
    
    iteration = 0
    max_iterations = 10
    
    while iteration < max_iterations:
        iteration += 1
        print(f"\n Итерация {iteration}")
        
        u, v = calculate_potentials(current_plan, costs)
        print(f"Потенциалы u: {[f'{x:.1f}' if not np.isnan(x) else 'NaN' for x in u]}")
        print(f"Потенциалы v: {[f'{x:.1f}' if not np.isnan(x) else 'NaN' for x in v]}")
        
        deltas, max_delta, max_i, max_j = check_optimality(current_plan, costs, u, v)
        print(f"Максимальная оценка: {max_delta:.2f} в клетке ({max_i}, {max_j})")
        
        if max_delta <= 1e-10:  
            print(" Достигнут оптимальный план")
            break
        
        print(f"Для улучшения плана нужно использовать клетку ({max_i}, {max_j})")
        
        old_cost = calculate_cost(current_plan, costs)
        
        current_plan[max_i, max_j] = min(supply[max_i] - np.sum(current_plan[max_i, :]), 
                                        demand[max_j] - np.sum(current_plan[:, max_j]))
        
        new_cost = calculate_cost(current_plan, costs)
        
        print(f"Новый план:\n{current_plan}")
        print(f"Старая стоимость: {old_cost}")
        print(f"Новая стоимость: {new_cost}")
        
        if new_cost >= old_cost:
            break
        
    print("фин результ:")

    final_cost = calculate_cost(current_plan, costs)
    print(f"Оптимальный план перевозок:")
    for i in range(len(supply)):
        for j in range(len(demand)):
            if current_plan[i, j] > 0:
                print(f"A{i+1} → B{j+1}: {current_plan[i, j]} ед. (стоимость: {costs[i, j]})")
    
    print(f"\nМин транспортные издержки: {final_cost} единиц")
    
    print("\nПроверка ограничений:")
    for i in range(len(supply)):
        actual_supply = np.sum(current_plan[i, :])
        print(f"A{i+1}: план {actual_supply}, запас {supply[i]}, {'да' if actual_supply == supply[i] else 'нет'}")
    
    for j in range(len(demand)):
        actual_demand = np.sum(current_plan[:, j])
        print(f"B{j+1}: план {actual_demand}, потребность {demand[j]}, {'да' if actual_demand == demand[j] else 'нет'}")
    
    return current_plan, final_cost

def main():

    costs = np.array([
        [24, 50, 55, 27, 16],
        [50, 47, 23, 17, 21],  
        [35, 59, 55, 27, 41]   
    ])
    
    supply = [200, 350, 300]
    
    demand = [270, 130, 190, 150, 110]
    
    optimal_plan, min_cost = transport_problem(costs, supply, demand)
    

    print("Выыод:")
    print("Метод потенциалов позволяет найти оптимальный план")
    print(f"транспортной задачи с минимальными издержками: {min_cost} единиц")

if __name__ == "__main__":
    main()