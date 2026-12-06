/**
 * Simulador M/M/c (c servidores com fila única), feito a partir do simulacao_v3.c.
 * As mudanças em relação ao v3 estão marcadas com NOVO.
 *
 * Compilar:  gcc simulacao_mmc.c -o simulacao_mmc -lm
 * Com -DUSA_RAND o programa usa o rand() do v3 no lugar do drand48().
 */
#include<stdio.h>
#include<stdlib.h>
#include<math.h>

#define MAX_SERVIDORES 1024

typedef struct Info_{
	unsigned long int numero_eventos;
	double soma_areas;
	double tempo_anterior;
} Info;

void iniciaInfo(Info *info){
	info->numero_eventos = 0;
	info->soma_areas = 0.0;
	info->tempo_anterior = 0.0;
}

//retorna um numero pseudo-aleatório entre (0,1]
//NOVO: usa drand48(); com o rand() do v3, alguns cenários ficavam abaixo da teoria
double aleatorio() {
#ifdef USA_RAND
	double u = rand() / ((double) RAND_MAX + 1);
#else
	double u = drand48();
#endif
	u = 1.0 - u; // limitando entre (0,1]
	return (u);
}

double min(double n1, double n2){
	if(n1 < n2) return n1;
	return n2;
}

int main() {

	Info en;
	Info ew_chegadas;
	Info ew_saidas;

	iniciaInfo(&en);
	iniciaInfo(&ew_chegadas);
	iniciaInfo(&ew_saidas);

	/**
	 * tempo médio entre chegadas
	 * tempo médio de atendimento
	 */
	double intervalo_chegadas;
	printf("Informe o tempo médio entre chegadas: ");
	scanf("%lF", &intervalo_chegadas);
	intervalo_chegadas = 1.0/intervalo_chegadas; // vira a taxa lambda

	double media_atendimento;
	printf("Informe o tempo médio dos atendimentos: ");
	scanf("%lF", &media_atendimento);
	media_atendimento = 1.0/media_atendimento; // vira a taxa mu

	/**
	 * NOVO: número de servidores
	 */
	int c;
	printf("Informe o número de servidores: ");
	scanf("%d", &c);
	if(c < 1 || c > MAX_SERVIDORES){
		printf("Número de servidores deve estar entre 1 e %d\n", MAX_SERVIDORES);
		exit(1);
	}

	/**
	 * por quanto tempo esta simulação executa?
	 */
	double tempo_simulacao;
	printf("Informe o tempo total de simulação: ");
	scanf("%lF", &tempo_simulacao);

	/**
	 * NOVO: tempo de aquecimento (0 = sem aquecimento).
	 * O que acontece antes dele é descartado.
	 */
	double tempo_aquecimento;
	printf("Informe o tempo de aquecimento: ");
	scanf("%lF", &tempo_aquecimento);
	if(tempo_aquecimento < 0 || tempo_aquecimento >= tempo_simulacao){
		printf("O aquecimento deve estar entre 0 e o tempo total\n");
		exit(1);
	}

	/**
	 * NOVO: semente lida da entrada, para repetir a simulação com sementes diferentes
	 */
	int sementeAleat;
	printf("Informe a semente: ");
	scanf("%d", &sementeAleat);
	srand48(sementeAleat);
	srand(sementeAleat);

	/**
	 * em que tempo estamos?
	 */
	double tempo_decorrido = 0.0;

	/**
	 * chegada do próximo "cliente"
	 */
	double chegada_cliente = (-1.0/intervalo_chegadas) * log(aleatorio());

	/**
	 * quantidade de "clientes" no sistema (em atendimento + esperando)
	 */
	unsigned long int fila = 0;

	/**
	 * NOVO: tempo de saída do "cliente" em cada servidor (INFINITY = servidor livre)
	 */
	double saida_cliente[MAX_SERVIDORES];
	for(int i = 0; i < c; i++){
		saida_cliente[i] = INFINITY;
	}

	/**
	 * medidas de interesse
	 */
	double soma_atendimentos = 0.0;//ocupação

	/**
	 * NOVO: controle do aquecimento
	 */
	int aquecimento_terminou = 0;
	unsigned long int chegadas_aquecimento = 0;

	/**
	 * "coração da simulação"
	 */
	while(tempo_decorrido < tempo_simulacao){

		//NOVO: servidor que termina o atendimento primeiro
		int servidor = 0;
		for(int i = 1; i < c; i++){
			if(saida_cliente[i] < saida_cliente[servidor]){
				servidor = i;
			}
		}

		//próximo evento: a próxima chegada ou a saída mais próxima
		tempo_decorrido = min(chegada_cliente, saida_cliente[servidor]);

		//NOVO: fim do aquecimento. Zera as áreas e recomeça a medir a partir de
		//tempo_aquecimento; os contadores de eventos continuam
		if(!aquecimento_terminou && tempo_decorrido > tempo_aquecimento){
			aquecimento_terminou = 1;

			en.soma_areas = 0.0;
			en.tempo_anterior = tempo_aquecimento;
			ew_chegadas.soma_areas = 0.0;
			ew_chegadas.tempo_anterior = tempo_aquecimento;
			ew_saidas.soma_areas = 0.0;
			ew_saidas.tempo_anterior = tempo_aquecimento;
			chegadas_aquecimento = ew_chegadas.numero_eventos;

			//da ocupação, fica só o que falta dos atendimentos em andamento
			soma_atendimentos = 0.0;
			for(int i = 0; i < c; i++){
				if(saida_cliente[i] != INFINITY){
					soma_atendimentos += saida_cliente[i] - tempo_aquecimento;
				}
			}
		}

		if(tempo_decorrido == chegada_cliente){
			if(fila < c){
				//tem servidor ocioso: procura qual é
				int livre = 0;
				while(saida_cliente[livre] != INFINITY){
					livre++;
				}
				//tempo de atendimento gerado
				saida_cliente[livre] = tempo_decorrido +
					(-1.0/media_atendimento) * log(aleatorio());

				//tempo trabalhando naquele atendimento
				soma_atendimentos += saida_cliente[livre] - tempo_decorrido;
			}
			fila++;
			//gerando a chegada do próximo "cliente"
			chegada_cliente = tempo_decorrido +
				(-1.0/intervalo_chegadas) * log(aleatorio());

			//calculando qtd media de "clientes"
			en.soma_areas += en.numero_eventos * (tempo_decorrido - en.tempo_anterior);
			en.tempo_anterior = tempo_decorrido;
			en.numero_eventos++;

			ew_chegadas.soma_areas += ew_chegadas.numero_eventos * (tempo_decorrido - ew_chegadas.tempo_anterior);
			ew_chegadas.tempo_anterior = tempo_decorrido;
			ew_chegadas.numero_eventos++;
		}else{
			fila--;
			if(fila >= c){
				//ainda tem gente esperando: o servidor já atende o próximo
				saida_cliente[servidor] = tempo_decorrido +
					(-1.0/media_atendimento) * log(aleatorio());

				//tempo trabalhando naquele atendimento
				soma_atendimentos += saida_cliente[servidor] - tempo_decorrido;
			}else{
				saida_cliente[servidor] = INFINITY;
			}

			//calculando qtd media de "clientes"
			en.soma_areas += en.numero_eventos * (tempo_decorrido - en.tempo_anterior);
			en.tempo_anterior = tempo_decorrido;
			en.numero_eventos--;

			ew_saidas.soma_areas += ew_saidas.numero_eventos * (tempo_decorrido - ew_saidas.tempo_anterior);
			ew_saidas.tempo_anterior = tempo_decorrido;
			ew_saidas.numero_eventos++;
		}
	}
	ew_chegadas.soma_areas += ew_chegadas.numero_eventos * (tempo_decorrido - ew_chegadas.tempo_anterior);
	ew_saidas.soma_areas += ew_saidas.numero_eventos * (tempo_decorrido - ew_saidas.tempo_anterior);
	//NOVO: as médias usam só a janela depois do aquecimento
	double janela = tempo_decorrido - tempo_aquecimento;
	unsigned long int chegadas = ew_chegadas.numero_eventos - chegadas_aquecimento;

	double lambda = chegadas / janela;
	double en_final = en.soma_areas/janela;
	double ew_final = (ew_chegadas.soma_areas - ew_saidas.soma_areas)/chegadas;

	printf("\n");
	//NOVO: dividido por c (ocupação média de cada servidor)
	printf("ocupação: %lF\n", soma_atendimentos/(c * janela));
	printf("E[N]: %lF\n", en_final);
	printf("E[W]: %lF\n", ew_final);

	printf("Erro de Little: %lF\n", en_final - (lambda * ew_final));

	exit(0);
}
