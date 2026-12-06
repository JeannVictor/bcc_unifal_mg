"""Verificação do ambiente, Docker (Kafka), tópico e produtor."""
import importlib.metadata
import re
import shutil
import subprocess
import sys
import time

from . import config


def verificar_ambiente() -> dict:
    """Confere Java, pyspark, confluent-kafka e Docker. Levanta RuntimeError com instruções."""
    info, erros = {}, []
    try:
        saida = subprocess.run(["java", "-version"], capture_output=True, text=True).stderr
        versao = re.search(r'version "(\d+)', saida)
        info["java"] = int(versao.group(1)) if versao else None
        if not info["java"] or info["java"] < 17:
            erros.append(f"Java 17 ou 21 é necessário (encontrado: {saida.splitlines()[0]})")
    except FileNotFoundError:
        erros.append("Java não encontrado no PATH (instale o Java 17 ou 21).")
    for pacote in ["pyspark", "confluent-kafka", "pandas", "matplotlib"]:
        try:
            info[pacote] = importlib.metadata.version(pacote)
        except importlib.metadata.PackageNotFoundError:
            erros.append(f"Pacote '{pacote}' ausente: pip install -r requirements.txt")
    if info.get("pyspark") and info["pyspark"] != "4.0.4":
        erros.append(f"pyspark 4.0.4 esperado (encontrado {info['pyspark']}).")
    if shutil.which("docker") is None:
        erros.append("Docker não encontrado no PATH.")
    else:
        r = subprocess.run(["docker", "compose", "version", "--short"], capture_output=True, text=True)
        if r.returncode != 0:
            erros.append("'docker compose' indisponível ou Docker parado: " + r.stderr.strip())
        info["docker_compose"] = r.stdout.strip()
    info["python"] = sys.version.split()[0]
    if erros:
        raise RuntimeError("Ambiente incompleto:\n- " + "\n- ".join(erros))
    return info


def _compose(*args):
    r = subprocess.run(["docker", "compose", *args], cwd=config.RAIZ, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"docker compose {' '.join(args)} falhou:\n{r.stderr}")
    return r.stderr + r.stdout


CONTAINERS_DO_KIT = ["kafka-spark", "kafka-ui-spark"]


def remover_conflitos() -> list[str]:
    """O compose do kit fixa nomes de container. Se outro projeto (ex.: as aulas) deixou
    containers parados com esses nomes, remove-os (o volume deles não é tocado).
    Se estiverem rodando, falha e pede para pará-los."""
    projeto = config.RAIZ.name.lower()
    removidos = []
    for nome in CONTAINERS_DO_KIT:
        r = subprocess.run(["docker", "inspect", "-f",
                            '{{.State.Running}}|{{index .Config.Labels "com.docker.compose.project"}}', nome],
                           capture_output=True, text=True)
        if r.returncode != 0:
            continue  # não existe
        rodando, dono = r.stdout.strip().split("|", 1)
        if dono == projeto:
            continue  # é deste projeto; o compose cuida
        if rodando == "true":
            raise RuntimeError(f"O container '{nome}' (projeto '{dono}') está rodando e usa o mesmo nome "
                               f"e portas do kit. Pare-o com: docker stop {nome}")
        subprocess.run(["docker", "rm", nome], check=True, capture_output=True)
        removidos.append(f"{nome} (projeto {dono})")
    return removidos


def resetar_docker() -> list[str]:
    """Derruba os containers e o volume do Kafka (apaga o tópico) e sobe tudo de novo.
    Devolve a lista de containers conflitantes removidos."""
    _compose("down", "-v")
    removidos = remover_conflitos()
    _compose("up", "-d")
    return removidos


def derrubar_docker():
    _compose("down", "-v")


def _admin():
    from confluent_kafka.admin import AdminClient
    return AdminClient(_conf_cliente())


def _conf_cliente(**extra) -> dict:
    # log_level 3: só erros (evita o ruído de "connection reset" enquanto o broker sobe)
    return {"bootstrap.servers": config.BOOTSTRAP, "log_level": 3, "log.connection.close": False, **extra}


def esperar_kafka(timeout: float = 180) -> float:
    """Espera o broker responder. Devolve o tempo de espera em segundos."""
    inicio = time.time()
    ultimo_erro = None
    while time.time() - inicio < timeout:
        try:
            meta = _admin().list_topics(timeout=5)
            if meta.brokers and meta.controller_id >= 0:
                return time.time() - inicio
        except Exception as e:  # broker ainda subindo
            ultimo_erro = e
            time.sleep(2)
    raise TimeoutError(f"Kafka não respondeu em {timeout}s: {ultimo_erro}")


def criar_topico(particoes: int = config.PARTICOES_TOPICO):
    from confluent_kafka.admin import NewTopic
    admin = _admin()
    futuros = admin.create_topics([NewTopic(config.TOPICO, num_partitions=particoes, replication_factor=1)])
    futuros[config.TOPICO].result(timeout=30)
    for _ in range(30):  # metadados podem demorar a propagar
        meta = admin.list_topics(config.TOPICO, timeout=5).topics.get(config.TOPICO)
        if (meta and meta.error is None and len(meta.partitions) == particoes
                and all(pm.leader >= 0 for pm in meta.partitions.values())):
            try:
                offsets_finais()
                return
            except Exception:
                pass
        time.sleep(1)
    raise RuntimeError("Tópico criado, mas os metadados não apareceram.")


def offsets_finais() -> dict:
    """Offset final (high watermark) de cada partição do tópico."""
    from confluent_kafka import Consumer, TopicPartition
    c = Consumer(_conf_cliente(**{"group.id": "dce540-inspecao", "enable.auto.commit": False}))
    try:
        meta = c.list_topics(config.TOPICO, timeout=10).topics[config.TOPICO]
        return {p: c.get_watermark_offsets(TopicPartition(config.TOPICO, p), timeout=10)[1]
                for p in sorted(meta.partitions)}
    finally:
        c.close()


def iniciar_produtor(n: int = config.N_EVENTOS, seed: int = config.SEED,
                     pausa: float = config.PAUSA_PRODUTOR) -> subprocess.Popen:
    """Dispara o produtor do kit em background; a saída vai para saida/produtor.log."""
    config.SAIDA.mkdir(parents=True, exist_ok=True)
    log = open(config.LOG_PRODUTOR, "w")
    cmd = [sys.executable, str(config.PRODUTOR), "--n", str(n), "--seed", str(seed),
           "--pausa", str(pausa), "--topico", config.TOPICO, "--bootstrap", config.BOOTSTRAP]
    return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=config.RAIZ)


def esperar_produtor(proc: subprocess.Popen, timeout: float = 900) -> str:
    proc.wait(timeout=timeout)
    texto = config.LOG_PRODUTOR.read_text()
    if proc.returncode != 0:
        raise RuntimeError(f"Produtor terminou com erro ({proc.returncode}):\n{texto}")
    return texto.strip().splitlines()[-1]
