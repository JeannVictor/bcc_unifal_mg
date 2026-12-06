import random
import time


class Heuristics:
    def __init__(self, instance_data):
        """
        Initialize the Heuristics class with the instance data.
        """
        self.graph = instance_data

        # A solution is represented as a list of edges,
        # where each edge is an ordered pair of nodes (u, v).
        self.best_solution: list[tuple[int, int]] = []

        # No problema bi-objetivo, guarda as soluções não dominadas
        # como (peso 1, peso 2, lista de arestas).
        self.fronteira_pareto = []

    def construtiva(self):
        """
        Constructive heuristic.
        """
        print("Executing construtiva algorithm...")

        # Escolha um vértice inicial de forma arbitrária
        # (por exemplo, o de menor grau).
        degrees = dict(self.graph.degree())
        start_vertex = min(degrees, key=degrees.get)

        visited = {start_vertex}
        path = []
        current_vertex = start_vertex

        # Escolha o próximo vértice a ser adicionado ao caminho
        # como aquele que possui o maior grau entre os vértices
        # ainda não visitados.
        # Repita o passo 2 até que todos os vértices tenham sido visitados.
        while len(visited) < len(self.graph):
            current_neighbors = list(self.graph.neighbors(current_vertex))
            max_degree = -1
            next_vertex = None

            for neighbor in current_neighbors:
                if neighbor not in visited:
                    if self.graph.degree(neighbor) > max_degree:
                        max_degree = self.graph.degree(neighbor)
                        next_vertex = neighbor

            if next_vertex is not None:
                path.append((current_vertex, next_vertex))
                visited.add(next_vertex)
                current_vertex = next_vertex
            else:
                break

        self.best_solution = path

    def evaluate(self):
        """
        Evaluate the solution.
        """
        cost = 0

        for u, v in self.best_solution:
            cost += self.graph[u][v]["weight"]

        return cost

    def check_solution(self):
        visited = set()

        for i, (u, v) in enumerate(self.best_solution):
            visited.add(u)

            if v not in visited:
                visited.add(v)
            else:
                return False, i

        return True, None

    def repair(self):
        """
        Repair the solution to make it valid.
        """
        valido, indice_falha = self.check_solution()

        if valido:
            print("Solução já é válida, não precisa de reparo.")
            return

        print("Solução é inválida, precisa de reparo.")

        path = self.best_solution[:indice_falha]

        visited = set()

        for u, v in path:
            visited.add(u)
            visited.add(v)

        current_vertex = path[-1][1]

        while len(visited) < len(self.graph):
            current_neighbors = list(self.graph.neighbors(current_vertex))
            max_degree = -1
            next_vertex = None

            for neighbor in current_neighbors:
                if neighbor not in visited:
                    if self.graph.degree(neighbor) > max_degree:
                        max_degree = self.graph.degree(neighbor)
                        next_vertex = neighbor

            if next_vertex is not None:
                path.append((current_vertex, next_vertex))
                visited.add(next_vertex)
                current_vertex = next_vertex
            else:
                break

        self.best_solution = path

        valido_final, indice_falha_final = self.check_solution()

        if valido_final:
            print("Reparo concluído: solução final é válida.")
        else:
            print(
                f"ATENÇÃO: reparo terminou, mas a solução ainda é inválida "
                f"(falha na aresta de índice {indice_falha_final})."
            )


    def local(self):
        """
        Local search heuristic.
        """
        print("Executing local search algorithm...")

        valido, _ = self.check_solution()

        if not valido:
            self.repair()

        valido, _ = self.check_solution()

        if not valido:
            print("Não foi possível obter uma solução válida.")
            return

        melhorou = True

        while melhorou:
            melhorou = False

            peso_antigo = self.evaluate()
            partial_solution = self.best_solution.copy()

            if not partial_solution:
                break

            ultima_aresta = partial_solution.pop()

            # Descobre o vértice final do caminho restante.
            if partial_solution:
                current_vertex = partial_solution[-1][1]
            else:
                current_vertex = ultima_aresta[0]

            visited = set()

            for u, v in partial_solution:
                visited.add(u)
                visited.add(v)

            visited.add(current_vertex)

            # Na primeira escolha, evita reconstruir imediatamente
            # a mesma aresta que acabou de ser removida.
            primeiro_movimento = True

            # Reconstrói o final do caminho.
            while len(visited) < len(self.graph):
                current_neighbors = list(
                    self.graph.neighbors(current_vertex)
                )

                max_weight = float("-inf")
                next_vertex = None

                for neighbor in current_neighbors:
                    if neighbor in visited:
                        continue

                    if (
                        primeiro_movimento
                        and neighbor == ultima_aresta[1]
                    ):
                        continue

                    weight = self.graph[current_vertex][neighbor]["weight"]

                    if weight > max_weight:
                        max_weight = weight
                        next_vertex = neighbor

                if next_vertex is None:
                    break

                partial_solution.append(
                    (current_vertex, next_vertex)
                )

                visited.add(next_vertex)
                current_vertex = next_vertex
                primeiro_movimento = False

            # Calcula o peso do caminho completamente reconstruído.
            peso_novo = 0

            for u, v in partial_solution:
                peso_novo += self.graph[u][v]["weight"]

            # Só substitui a solução quando existe melhoria estrita.
            if peso_novo > peso_antigo:
                self.best_solution = partial_solution
                melhorou = True

                print(
                    f"Melhoria encontrada: "
                    f"{peso_antigo} -> {peso_novo}"
                )

        print(
            f"Busca local finalizada. "
            f"Peso final: {self.evaluate()}"
        )

    def vizinhanca(self, quantidade_arestas, tempo_final):
        """
        Gera um vizinho removendo arestas do final do caminho e
        reconstruindo essa parte de forma gulosa.
        """
        if quantidade_arestas > len(self.best_solution):
            return None

        partial_solution = self.best_solution.copy()
        arestas_removidas = []

        for _ in range(quantidade_arestas):
            arestas_removidas.insert(0, partial_solution.pop())

        if partial_solution:
            current_vertex = partial_solution[-1][1]
        else:
            current_vertex = arestas_removidas[0][0]

        visited = set()

        for u, v in partial_solution:
            visited.add(u)
            visited.add(v)

        visited.add(current_vertex)
        primeiro_movimento = True
        antigo_proximo_vertice = arestas_removidas[0][1]

        while len(visited) < len(self.graph):
            if time.perf_counter() >= tempo_final:
                return None

            current_neighbors = list(
                self.graph.neighbors(current_vertex)
            )

            max_weight = float("-inf")
            next_vertex = None

            for neighbor in current_neighbors:
                if neighbor in visited:
                    continue

                if (
                    primeiro_movimento
                    and neighbor == antigo_proximo_vertice
                ):
                    continue

                weight = self.graph[current_vertex][neighbor]["weight"]

                if weight > max_weight:
                    max_weight = weight
                    next_vertex = neighbor

            if next_vertex is None:
                break

            partial_solution.append(
                (current_vertex, next_vertex)
            )

            visited.add(next_vertex)
            current_vertex = next_vertex
            primeiro_movimento = False

        return partial_solution

    def vnd(self, tempo_maximo=30):
        """
        Variable Neighborhood Descent (VND).
        """
        print("Executing VND algorithm...")

        inicio = time.perf_counter()
        tempo_final = inicio + tempo_maximo

        if not self.best_solution:
            self.construtiva()

        valido, _ = self.check_solution()

        if not valido:
            self.repair()

        estruturas_vizinhanca = [1, 2, 3]
        k = 0

        while (
            k < len(estruturas_vizinhanca)
            and time.perf_counter() < tempo_final
        ):
            peso_antigo = self.evaluate()
            quantidade_arestas = estruturas_vizinhanca[k]

            nova_solucao = self.vizinhanca(
                quantidade_arestas,
                tempo_final,
            )

            if nova_solucao is None:
                break

            peso_novo = 0

            for u, v in nova_solucao:
                peso_novo += self.graph[u][v]["weight"]

            if peso_novo > peso_antigo:
                self.best_solution = nova_solucao
                k = 0

                print(
                    f"Melhoria encontrada: "
                    f"{peso_antigo} -> {peso_novo}"
                )
            else:
                k += 1

        tempo_execucao = time.perf_counter() - inicio

        print(
            f"VND finalizado. "
            f"Peso final: {self.evaluate()}. "
            f"Tempo: {tempo_execucao:.4f} segundos"
        )

    def perturbacao(self, tempo_final):
        """Remove uma parte do caminho e a reconstrói com aleatoriedade."""
        if not self.best_solution:
            return []

        quantidade = random.randint(
            1,
            min(10, len(self.best_solution)),
        )
        nova_solucao = self.best_solution[:-quantidade]

        if nova_solucao:
            atual = nova_solucao[-1][1]
        else:
            atual = self.best_solution[0][0]

        visitados = {atual}
        for u, v in nova_solucao:
            visitados.add(u)
            visitados.add(v)

        while time.perf_counter() < tempo_final:
            candidatos = [
                vizinho
                for vizinho in self.graph.neighbors(atual)
                if vizinho not in visitados
            ]

            if not candidatos:
                break

            candidatos.sort(
                key=lambda vizinho: self.graph[atual][vizinho]["weight"],
                reverse=True,
            )
            proximo = random.choice(candidatos[:3])
            nova_solucao.append((atual, proximo))
            visitados.add(proximo)
            atual = proximo

        return nova_solucao

    def ils(self, tempo_maximo=30):
        """Iterated Local Search com limite máximo de 30 segundos."""
        print("Executing ILS algorithm...")

        inicio = time.perf_counter()
        tempo_maximo = min(30, tempo_maximo)
        tempo_final = inicio + tempo_maximo

        self.construtiva()

        # Busca local inicial respeitando o mesmo limite de tempo do ILS.
        while time.perf_counter() < tempo_final:
            peso_atual = self.evaluate()
            vizinho = self.vizinhanca(1, tempo_final)

            if vizinho is None:
                break

            peso_vizinho = sum(
                self.graph[u][v]["weight"] for u, v in vizinho
            )

            if peso_vizinho > peso_atual:
                self.best_solution = vizinho
            else:
                break

        melhor_solucao = self.best_solution.copy()
        melhor_peso = self.evaluate()

        while time.perf_counter() < tempo_final:
            solucao_base = melhor_solucao.copy()
            self.best_solution = solucao_base
            solucao_perturbada = self.perturbacao(tempo_final)

            if time.perf_counter() >= tempo_final:
                break

            self.best_solution = solucao_perturbada

            # Busca local usando a vizinhança desenvolvida anteriormente.
            while time.perf_counter() < tempo_final:
                peso_atual = self.evaluate()
                vizinho = self.vizinhanca(1, tempo_final)

                if vizinho is None:
                    break

                peso_vizinho = sum(
                    self.graph[u][v]["weight"] for u, v in vizinho
                )

                if peso_vizinho > peso_atual:
                    self.best_solution = vizinho
                else:
                    break

            peso_atual = self.evaluate()

            if peso_atual > melhor_peso:
                melhor_solucao = self.best_solution.copy()
                melhor_peso = peso_atual
                print(f"Melhoria encontrada: {melhor_peso}")

        self.best_solution = melhor_solucao
        tempo_execucao = time.perf_counter() - inicio

        print(
            f"ILS finalizado. Peso final: {melhor_peso}. "
            f"Tempo: {tempo_execucao:.4f} segundos"
        )

    def peso_caminho(self, caminho):
        """Calcula o peso de um caminho representado por vértices."""
        return sum(
            self.graph[caminho[i]][caminho[i + 1]]["weight"]
            for i in range(len(caminho) - 1)
        )

    def criar_individuo(self, vertices, tempo_final):
        """Cria um caminho aleatório e válido."""
        atual = random.choice(vertices)
        caminho = [atual]
        visitados = {atual}

        while time.perf_counter() < tempo_final:
            candidatos = [
                vizinho
                for vizinho in self.graph.neighbors(atual)
                if vizinho not in visitados
            ]

            if not candidatos:
                break

            amostra = random.sample(candidatos, min(3, len(candidatos)))
            proximo = max(
                amostra,
                key=lambda vizinho: self.graph[atual][vizinho]["weight"],
            )

            # Depois da primeira aresta, não compensa adicionar peso negativo.
            if (
                len(caminho) >= 2
                and self.graph[atual][proximo]["weight"] <= 0
            ):
                break

            caminho.append(proximo)
            visitados.add(proximo)
            atual = proximo

        return caminho

    def selecao_torneio(self, populacao):
        """Seleciona um indivíduo por torneio."""
        participantes = random.sample(
            populacao,
            min(3, len(populacao)),
        )
        return max(participantes, key=lambda individuo: individuo[1])[0]

    def cruzamento(self, pai_1, pai_2):
        """Cruza dois caminhos usando um vértice comum."""
        caminho_1 = pai_1.copy()
        caminho_2 = pai_2.copy()

        if random.random() < 0.5:
            caminho_1.reverse()

        if random.random() < 0.5:
            caminho_2.reverse()

        vertices_comuns = list(set(caminho_1) & set(caminho_2))

        if not vertices_comuns:
            return pai_1.copy()

        vertice_corte = random.choice(vertices_comuns)
        indice_1 = caminho_1.index(vertice_corte)
        indice_2 = caminho_2.index(vertice_corte)

        filho = caminho_1[:indice_1 + 1]
        visitados = set(filho)

        for vertice in caminho_2[indice_2 + 1:]:
            if vertice in visitados:
                break

            filho.append(vertice)
            visitados.add(vertice)

        if len(filho) < 2:
            return pai_1.copy()

        return filho

    def mutacao(self, caminho, tempo_final):
        """Remove e reconstrói uma parte do final do caminho."""
        if len(caminho) < 2:
            return caminho

        novo_caminho = caminho.copy()

        if random.random() < 0.5:
            novo_caminho.reverse()

        quantidade = random.randint(
            1,
            min(10, len(novo_caminho) - 1),
        )
        novo_caminho = novo_caminho[:-quantidade]
        visitados = set(novo_caminho)
        atual = novo_caminho[-1]

        while time.perf_counter() < tempo_final:
            candidatos = [
                vizinho
                for vizinho in self.graph.neighbors(atual)
                if vizinho not in visitados
            ]

            if not candidatos:
                break

            amostra = random.sample(candidatos, min(3, len(candidatos)))
            proximo = max(
                amostra,
                key=lambda vizinho: self.graph[atual][vizinho]["weight"],
            )

            if (
                len(novo_caminho) >= 2
                and self.graph[atual][proximo]["weight"] <= 0
            ):
                break

            novo_caminho.append(proximo)
            visitados.add(proximo)
            atual = proximo

        if len(novo_caminho) < 2:
            return caminho

        return novo_caminho

    def genetico(self, tempo_maximo=30):
        """Algoritmo genético com limite máximo de 30 segundos."""
        print("Executing genetic algorithm...")

        inicio = time.perf_counter()
        tempo_maximo = min(30, max(0, tempo_maximo))
        tempo_final = inicio + max(0, tempo_maximo - 0.01)
        tamanho_populacao = 20
        taxa_mutacao = 0.20

        if self.graph.number_of_edges() == 0:
            print("O grafo não possui arestas.")
            return

        vertices = [
            vertice
            for vertice, grau in self.graph.degree()
            if grau > 0
        ]

        # Garante que a população comece com pelo menos um caminho válido.
        u, v = next(iter(self.graph.edges()))
        melhor_caminho = [u, v]
        melhor_peso = self.peso_caminho(melhor_caminho)
        populacao = [(melhor_caminho.copy(), melhor_peso)]

        while (
            len(populacao) < tamanho_populacao
            and time.perf_counter() < tempo_final
        ):
            caminho = self.criar_individuo(vertices, tempo_final)

            if len(caminho) >= 2:
                peso = self.peso_caminho(caminho)
                populacao.append((caminho, peso))

                if peso > melhor_peso:
                    melhor_caminho = caminho.copy()
                    melhor_peso = peso

        geracoes = 0

        while time.perf_counter() < tempo_final:
            # Elitismo: a melhor solução passa para a próxima geração.
            nova_populacao = [(melhor_caminho.copy(), melhor_peso)]

            while (
                len(nova_populacao) < tamanho_populacao
                and time.perf_counter() < tempo_final
            ):
                pai_1 = self.selecao_torneio(populacao)
                pai_2 = self.selecao_torneio(populacao)
                filho = self.cruzamento(pai_1, pai_2)

                if random.random() < taxa_mutacao:
                    filho = self.mutacao(filho, tempo_final)

                peso = self.peso_caminho(filho)
                nova_populacao.append((filho, peso))

                if peso > melhor_peso:
                    melhor_caminho = filho.copy()
                    melhor_peso = peso

            populacao = nova_populacao
            geracoes += 1

        self.best_solution = list(
            zip(melhor_caminho, melhor_caminho[1:])
        )
        tempo_execucao = time.perf_counter() - inicio

        print(
            f"Algoritmo genético finalizado. "
            f"Peso final: {melhor_peso}. "
            f"Gerações: {geracoes}. "
            f"Tempo: {tempo_execucao:.4f} segundos"
        )

    # ------------------------------------------------------------------
    # BRKGA (Biased Random-Key Genetic Algorithm)
    # ------------------------------------------------------------------

    def decodificador(self, chaves, adj):
        """
        Decodificador do BRKGA.

        O cromossomo tem uma chave aleatória em [0, 1) para cada vértice.
        O caminho começa no vértice de maior chave e, a cada passo, vai para
        o vizinho ainda não visitado com maior valor de peso * (0.9 + 0.2 * chave):
        a chave só desempata/perturba a escolha gulosa pelo peso.
        Como nunca se repete vértice, todo cromossomo gera um caminho simples
        válido. Devolve (peso, lista de vértices do caminho).
        """
        n = len(chaves)
        atual = max(range(n), key=lambda v: chaves[v] if adj[v] else -1.0)
        visitado = [False] * n
        visitado[atual] = True
        caminho = [atual]
        peso = 0.0

        while True:
            melhor_pontuacao = float("-inf")
            proximo = None
            peso_proximo = 0.0

            for vizinho, w in adj[atual]:
                if visitado[vizinho]:
                    continue
                pontuacao = w * (0.9 + 0.2 * chaves[vizinho])
                if pontuacao > melhor_pontuacao:
                    melhor_pontuacao = pontuacao
                    proximo = vizinho
                    peso_proximo = w

            if proximo is None:
                break

            visitado[proximo] = True
            caminho.append(proximo)
            peso += peso_proximo
            atual = proximo

        return peso, caminho

    def brkga(self, tempo_maximo=30, tamanho_populacao=50, frac_elite=0.15,
              frac_mutantes=0.15, prob_heranca=0.7):
        """BRKGA com limite máximo de 30 segundos."""
        print("Executing BRKGA algorithm...")

        inicio = time.perf_counter()
    
        tempo_final = inicio + max(0, min(30, tempo_maximo) - 1.5)

        if self.graph.number_of_edges() == 0:
            print("O grafo não possui arestas.")
            return

        n = self.graph.number_of_nodes()
        indice = {v: i for i, v in enumerate(self.graph.nodes())}
        nomes = list(self.graph.nodes())
        adj = [[] for _ in range(n)]
        for u, v, w in self.graph.edges(data="weight"):
            adj[indice[u]].append((indice[v], w))
            adj[indice[v]].append((indice[u], w))

        n_elite = max(1, int(tamanho_populacao * frac_elite))
        n_mutantes = max(1, int(tamanho_populacao * frac_mutantes))

        def novo_individuo(chaves):
            peso, caminho = self.decodificador(chaves, adj)
            return (peso, chaves, caminho)

        populacao = []
        while len(populacao) < tamanho_populacao and time.perf_counter() < tempo_final:
            populacao.append(novo_individuo([random.random() for _ in range(n)]))

        geracoes = 0
        while len(populacao) > n_elite and time.perf_counter() < tempo_final:
            populacao.sort(key=lambda ind: ind[0], reverse=True)
            elite = populacao[:n_elite]
            resto = populacao[n_elite:]

            nova = list(elite)
            for _ in range(n_mutantes):
                if time.perf_counter() >= tempo_final:
                    break
                nova.append(novo_individuo([random.random() for _ in range(n)]))

            # Restante: cruzamento enviesado (um pai da elite, outro do resto).
            while len(nova) < tamanho_populacao and time.perf_counter() < tempo_final:
                pai_elite = random.choice(elite)[1]
                pai_resto = random.choice(resto)[1]
                filho = [
                    a if random.random() < prob_heranca else b
                    for a, b in zip(pai_elite, pai_resto)
                ]
                nova.append(novo_individuo(filho))

            populacao = nova
            geracoes += 1

        melhor_peso, _, melhor_caminho = max(populacao, key=lambda ind: ind[0])
        melhor_caminho = [nomes[i] for i in melhor_caminho]
        self.best_solution = list(zip(melhor_caminho, melhor_caminho[1:]))

        print(
            f"BRKGA finalizado. Peso final: {melhor_peso}. "
            f"Gerações: {geracoes}. "
            f"Tempo: {time.perf_counter() - inicio:.4f} segundos"
        )

    # ------------------------------------------------------------------
    # NSGA-II BRKGA (caminho mais longo bi-objetivo)
    # ------------------------------------------------------------------

    def avaliar_biobjetivo(self, solucao=None):
        """Calcula os dois pesos de uma solução representada por arestas."""
        if solucao is None:
            solucao = self.best_solution

        peso_1 = 0
        peso_2 = 0

        for u, v in solucao:
            peso_1 += self.graph[u][v]["weight"]
            peso_2 += self.graph[u][v].get("weight2", 0)

        return peso_1, peso_2

    def domina(self, a, b):
        """Verifica se os objetivos a dominam os objetivos b (maximização)."""
        return a[0] >= b[0] and a[1] >= b[1] and a != b

    def ordenacao_nao_dominada(self, objetivos):
        """
        Ordenação rápida por não dominância do NSGA-II.
        Devolve as frentes como listas de índices da população.
        """
        n = len(objetivos)
        dominados = [[] for _ in range(n)]
        contador = [0] * n
        frentes = [[]]

        for p in range(n):
            for q in range(p + 1, n):
                if self.domina(objetivos[p], objetivos[q]):
                    dominados[p].append(q)
                    contador[q] += 1
                elif self.domina(objetivos[q], objetivos[p]):
                    dominados[q].append(p)
                    contador[p] += 1

        for p in range(n):
            if contador[p] == 0:
                frentes[0].append(p)

        i = 0
        while frentes[i]:
            proxima = []
            for p in frentes[i]:
                for q in dominados[p]:
                    contador[q] -= 1
                    if contador[q] == 0:
                        proxima.append(q)
            frentes.append(proxima)
            i += 1

        frentes.pop()
        return frentes

    def distancia_aglomeracao(self, frente, objetivos):
        """Distância de aglomeração (crowding distance) de uma frente."""
        distancia = {i: 0.0 for i in frente}

        for m in range(2):
            ordenada = sorted(frente, key=lambda i: objetivos[i][m])
            minimo = objetivos[ordenada[0]][m]
            maximo = objetivos[ordenada[-1]][m]
            distancia[ordenada[0]] = float("inf")
            distancia[ordenada[-1]] = float("inf")

            if maximo == minimo:
                continue

            for k in range(1, len(ordenada) - 1):
                distancia[ordenada[k]] += (
                    objetivos[ordenada[k + 1]][m]
                    - objetivos[ordenada[k - 1]][m]
                ) / (maximo - minimo)

        return distancia

    def decodificador_biobjetivo(self, chaves, adj):
        """
        Decodificador do NSGA-II BRKGA.

        O cromossomo tem uma chave para cada vértice e uma chave extra no
        final, que define o quanto cada objetivo pesa na escolha do próximo
        vértice: lam * peso 1 + (1 - lam) * peso 2. Assim, cromossomos
        diferentes exploram regiões diferentes da fronteira de Pareto.
        O restante funciona como no decodificador do BRKGA.
        Devolve ((peso 1, peso 2), lista de vértices do caminho).
        """
        n = len(chaves) - 1
        lam = chaves[-1]
        atual = max(range(n), key=lambda v: chaves[v] if adj[v] else -1.0)
        visitado = [False] * n
        visitado[atual] = True
        caminho = [atual]
        peso_1 = 0.0
        peso_2 = 0.0

        while True:
            melhor_pontuacao = float("-inf")
            proximo = None
            pesos_proximo = (0.0, 0.0)

            for vizinho, w1, w2 in adj[atual]:
                if visitado[vizinho]:
                    continue
                pontuacao = (lam * w1 + (1 - lam) * w2) * (0.9 + 0.2 * chaves[vizinho])
                if pontuacao > melhor_pontuacao:
                    melhor_pontuacao = pontuacao
                    proximo = vizinho
                    pesos_proximo = (w1, w2)

            if proximo is None:
                break

            visitado[proximo] = True
            caminho.append(proximo)
            peso_1 += pesos_proximo[0]
            peso_2 += pesos_proximo[1]
            atual = proximo

        return (peso_1, peso_2), caminho

    def nsga2_brkga(self, tempo_maximo=30, tamanho_populacao=50, frac_elite=0.15,
                    frac_mutantes=0.15, prob_heranca=0.7):
        """NSGA-II BRKGA com limite máximo de 30 segundos."""
        print("Executing NSGA-II BRKGA algorithm...")

        inicio = time.perf_counter()

        tempo_final = inicio + max(0, min(30, tempo_maximo) - 1.5)
        self.fronteira_pareto = []

        if self.graph.number_of_edges() == 0:
            print("O grafo não possui arestas.")
            return

        n = self.graph.number_of_nodes()
        indice = {v: i for i, v in enumerate(self.graph.nodes())}
        nomes = list(self.graph.nodes())
        adj = [[] for _ in range(n)]
        for u, v, dados in self.graph.edges(data=True):
            w1 = dados["weight"]
            w2 = dados.get("weight2", w1)
            adj[indice[u]].append((indice[v], w1, w2))
            adj[indice[v]].append((indice[u], w1, w2))

        n_elite = max(1, int(tamanho_populacao * frac_elite))
        n_mutantes = max(1, int(tamanho_populacao * frac_mutantes))

        def novo_individuo(chaves):
            objetivos, caminho = self.decodificador_biobjetivo(chaves, adj)
            return (objetivos, chaves, caminho)

        def ordenar(populacao):
            # Ordem do NSGA-II: primeiro pela frente, depois pela
            # distância de aglomeração (maior primeiro).
            objetivos = [ind[0] for ind in populacao]
            frentes = self.ordenacao_nao_dominada(objetivos)
            ordem = []
            for frente in frentes:
                distancia = self.distancia_aglomeracao(frente, objetivos)
                ordem.extend(sorted(frente, key=lambda i: distancia[i], reverse=True))
            return [populacao[i] for i in ordem], [populacao[i] for i in frentes[0]]

        # Arquivo com todas as soluções não dominadas encontradas.
        arquivo = {}

        def atualizar_arquivo(frente):
            for objetivos, _, caminho in frente:
                if objetivos in arquivo:
                    continue
                if any(self.domina(outro, objetivos) for outro in arquivo):
                    continue
                for outro in [o for o in arquivo if self.domina(objetivos, o)]:
                    del arquivo[outro]
                arquivo[objetivos] = caminho

        populacao = [novo_individuo([random.random() for _ in range(n + 1)])]
        while len(populacao) < tamanho_populacao and time.perf_counter() < tempo_final:
            populacao.append(novo_individuo([random.random() for _ in range(n + 1)]))

        geracoes = 0
        while len(populacao) > n_elite and time.perf_counter() < tempo_final:
            populacao, primeira_frente = ordenar(populacao)
            atualizar_arquivo(primeira_frente)
            elite = populacao[:n_elite]
            resto = populacao[n_elite:]

            nova = list(elite)
            for _ in range(n_mutantes):
                if time.perf_counter() >= tempo_final:
                    break
                nova.append(novo_individuo([random.random() for _ in range(n + 1)]))

            # Restante: cruzamento enviesado (um pai da elite, outro do resto).
            while len(nova) < tamanho_populacao and time.perf_counter() < tempo_final:
                pai_elite = random.choice(elite)[1]
                pai_resto = random.choice(resto)[1]
                filho = [
                    a if random.random() < prob_heranca else b
                    for a, b in zip(pai_elite, pai_resto)
                ]
                nova.append(novo_individuo(filho))

            populacao = nova
            geracoes += 1

        _, primeira_frente = ordenar(populacao)
        atualizar_arquivo(primeira_frente)

        for (peso_1, peso_2), caminho in sorted(arquivo.items(), reverse=True):
            caminho = [nomes[i] for i in caminho]
            self.fronteira_pareto.append(
                (peso_1, peso_2, list(zip(caminho, caminho[1:])))
            )

        # Para os métodos mono-objetivo, a melhor solução é a de maior peso 1.
        self.best_solution = self.fronteira_pareto[0][2]

        print(
            f"NSGA-II BRKGA finalizado. "
            f"Soluções na fronteira: {len(self.fronteira_pareto)}. "
            f"Gerações: {geracoes}. "
            f"Tempo: {time.perf_counter() - inicio:.4f} segundos"
        )

        for peso_1, peso_2, _ in self.fronteira_pareto:
            print(f"  peso 1: {peso_1}, peso 2: {peso_2}")
