import pytest
from motor import MotorAlocacao, Sala, Equipe

@pytest.fixture
def cenario_base():
    salas = [
        Sala(id_sala="101", andar=1, capacidade=30, acessivel=True),
        Sala(id_sala="102", andar=1, capacidade=50, acessivel=False),
        Sala(id_sala="201", andar=2, capacidade=20, acessivel=True)
    ]
    equipes = [
        Equipe(id_equipe="E1", nome="Alpha", tamanho=25, precisa_acessibilidade=True),
        Equipe(id_equipe="E2", nome="Beta", tamanho=45),
        Equipe(id_equipe="E3", nome="Gama", tamanho=15)
    ]
    return salas, equipes

def test_capacidade_nunca_excedida(cenario_base):
    salas, equipes = cenario_base
    motor = MotorAlocacao(salas=salas)
    resultado = motor.executar(equipes=equipes)
    
    capacidade_salas = {s.id_sala: s.capacidade for s in salas}
    tamanho_equipes = {e.nome: e.tamanho for e in equipes}

    for alocacao in resultado["alocacoes"]:
        cap_sala = capacidade_salas[alocacao.sala]
        tam_equipe = tamanho_equipes[alocacao.equipe]
        
        assert tam_equipe <= cap_sala, f"Erro: Equipe {alocacao.equipe} ({tam_equipe} pessoas) alocada em sala de capacidade {cap_sala}!"

def test_expansao_capacidade_nao_piora_resultado(cenario_base):
    salas, equipes = cenario_base
    
    motor_base = MotorAlocacao(salas=[Sala(**vars(s)) for s in salas])
    resultado_base = motor_base.executar(equipes=equipes)
    alocacoes_iniciais = resultado_base["metricas"]["equipes_alocadas"]
    
    salas_expandidas = salas + [Sala(id_sala="999", andar=9, capacidade=100, acessivel=True)]
    motor_expandido = MotorAlocacao(salas=salas_expandidas)
    resultado_expandido = motor_expandido.executar(equipes=equipes)
    alocacoes_novas = resultado_expandido["metricas"]["equipes_alocadas"]
    
    assert alocacoes_novas >= alocacoes_iniciais, "Adicionar uma nova sala reduziu o número de equipes alocadas!"

def test_remocao_restricao_aumenta_ou_mantem_alocacoes():
    salas = [Sala(id_sala="101", andar=1, capacidade=50, acessivel=False)]
    
    equipe_com_restricao = [Equipe(id_equipe="E1", nome="Alpha", tamanho=40, precisa_acessibilidade=True)]
    motor_restrito = MotorAlocacao(salas=[Sala(**vars(s)) for s in salas])
    res_restrito = motor_restrito.executar(equipes=equipe_com_restricao)
    
    equipe_sem_restricao = [Equipe(id_equipe="E1", nome="Alpha", tamanho=40, precisa_acessibilidade=False)]
    motor_livre = MotorAlocacao(salas=[Sala(**vars(s)) for s in salas])
    res_livre = motor_livre.executar(equipes=equipe_sem_restricao)
    
    alocacoes_com_restricao = res_restrito["metricas"]["equipes_alocadas"]
    alocacoes_sem_restricao = res_livre["metricas"]["equipes_alocadas"]
    
    assert alocacoes_sem_restricao >= alocacoes_com_restricao
    assert alocacoes_com_restricao == 0 
    assert alocacoes_sem_restricao == 1 

def test_todas_alocacoes_possuem_justificativa(cenario_base):
    salas, equipes = cenario_base
    motor = MotorAlocacao(salas=salas)
    resultado = motor.executar(equipes=equipes)
    
    for alocacao in resultado["alocacoes"]:
        assert isinstance(alocacao.justificativa, str)
        assert len(alocacao.justificativa) > 10, "A justificativa está vazia ou é muito curta!"
        # Atualizamos a palavra exata que o teste procura para bater com o novo motor
        assert "Ocupação:" in alocacao.justificativa, "A justificativa não informa a ocupação, ferindo a explicabilidade."