from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime

@dataclass
class Sala:
    id_sala: str
    andar: int
    capacidade: int
    acessivel: bool
    disponivel: bool = True

@dataclass
class Equipe:
    id_equipe: str
    nome: str
    tamanho: int
    precisa_acessibilidade: bool = False
    andar_preferencial: Optional[int] = None

@dataclass
class RegistroAlocacao:
    equipe: str
    sala: str
    ocupacao_prevista: float
    justificativa: str

@dataclass
class RegistroFalha:
    equipe: str
    motivo: str

class MotorAlocacao:
    def __init__(self, salas: List[Sala]):
        self.salas = salas

    def _avaliar_candidatas(self, equipe: Equipe, salas_disponiveis: List[Sala]):
        candidatas = []
        
        for sala in salas_disponiveis:
            if sala.capacidade < equipe.tamanho:
                continue
            
            if equipe.precisa_acessibilidade and not sala.acessivel:
                continue

            taxa_ocupacao = equipe.tamanho / sala.capacidade
            score = taxa_ocupacao * 100 
            
            if taxa_ocupacao < 0.5:
                score -= 30 
                
            if equipe.andar_preferencial == sala.andar:
                score += 20
                
            candidatas.append({
                "sala": sala,
                "score": score,
                "taxa_ocupacao": taxa_ocupacao
            })
            
        candidatas.sort(key=lambda x: x["score"], reverse=True)
        return candidatas

    def executar(self, equipes: List[Equipe]) -> Dict:
        alocacoes = []
        falhas = []
        
        equipes_ordenadas = sorted(equipes, key=lambda e: e.tamanho, reverse=True)

        for equipe in equipes_ordenadas:
            salas_disponiveis = [s for s in self.salas if s.disponivel]
            candidatas = self._avaliar_candidatas(equipe, salas_disponiveis)

            if not candidatas:
                falhas.append(RegistroFalha(
                    equipe=equipe.nome,
                    motivo=f"Nenhuma sala disponível atende aos requisitos de capacidade mínima ({equipe.tamanho}) e acessibilidade."
                ))
                continue

            melhor_opcao = candidatas[0]
            sala_escolhida = melhor_opcao["sala"]
            taxa_ocup = melhor_opcao["taxa_ocupacao"]
            
            sala_escolhida.disponivel = False

            justificativa = (
                f"Sala {sala_escolhida.id_sala} recomendada. "
                f"Capacidade: {sala_escolhida.capacidade} | Equipe: {equipe.tamanho}. "
                f"Ocupação prevista: {taxa_ocup*100:.1f}%. "
                f"Restrições essenciais atendidas. "
                f"Alternativas avaliadas: {len(candidatas)}. "
            )
            
            if equipe.andar_preferencial == sala_escolhida.andar:
                justificativa += "Restrição de andar preferencial atendida com sucesso. "
            else:
                justificativa += "Apresentou o melhor equilíbrio contra a ociosidade dentre as disponíveis."

            alocacoes.append(RegistroAlocacao(
                equipe=equipe.nome,
                sala=sala_escolhida.id_sala,
                ocupacao_prevista=taxa_ocup,
                justificativa=justificativa
            ))

        ocupacao_media = sum(a.ocupacao_prevista for a in alocacoes) / len(alocacoes) if alocacoes else 0

        return {
            "id_execucao": f"exec-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "data_hora": datetime.now().isoformat(),
            "algoritmo": "heuristica-score-v1",
            "metricas": {
                "equipes_analisadas": len(equipes),
                "equipes_alocadas": len(alocacoes),
                "equipes_sem_sala": len(falhas),
                "ocupacao_media_global": f"{ocupacao_media * 100:.1f}%"
            },
            "alocacoes": alocacoes,
            "alertas_excecoes": falhas
        }

if __name__ == "__main__":
    salas_predio = [
        Sala(id_sala="701", andar=7, capacidade=50, acessivel=True),
        Sala(id_sala="702", andar=7, capacidade=20, acessivel=False),
        Sala(id_sala="503", andar=5, capacidade=30, acessivel=True),
        Sala(id_sala="401", andar=4, capacidade=80, acessivel=True)
    ]

    equipes_demanda = [
        Equipe(id_equipe="E1", nome="Desenvolvimento A", tamanho=46, andar_preferencial=7),
        Equipe(id_equipe="E2", nome="RH", tamanho=28, precisa_acessibilidade=True, andar_preferencial=5),
        Equipe(id_equipe="E3", nome="Marketing", tamanho=18),
        Equipe(id_equipe="E4", nome="Equipe Delta (Gigante)", tamanho=92)
    ]

    motor = MotorAlocacao(salas=salas_predio)
    resultado = motor.executar(equipes=equipes_demanda)

    print(f"--- RELATÓRIO DE EXECUÇÃO: {resultado['id_execucao']} ---\n")
    
    print("MÉTRICAS GERAIS:")
    for key, value in resultado['metricas'].items():
        print(f"- {key}: {value}")
        
    print("\n✅ ALOCAÇÕES REALIZADAS:")
    for aloc in resultado['alocacoes']:
        print(f"Equipe: {aloc.equipe} -> Sala {aloc.sala}")
        print(f"   Justificativa: {aloc.justificativa}\n")
        
    print("⚠️ ALERTAS E EXCEÇÕES:")
    for falha in resultado['alertas_excecoes']:
        print(f"ALERTA para {falha.equipe}: {falha.motivo}")