from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime
import json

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
                "sala": sala, "score": score, "taxa_ocupacao": taxa_ocupacao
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
                    motivo=f"Capacidade mínima ({equipe.tamanho}) ou acessibilidade não atendida."
                ))
                continue

            melhor = candidatas[0]
            sala_escolhida = melhor["sala"]
            taxa_ocup = melhor["taxa_ocupacao"]
            sala_escolhida.disponivel = False

            justificativa = f"Sala {sala_escolhida.id_sala} recomendada (Ocupação: {taxa_ocup*100:.1f}%). "
            if equipe.andar_preferencial == sala_escolhida.andar:
                justificativa += "Andar preferencial atendido."
            else:
                justificativa += "Melhor equilíbrio contra ociosidade."

            alocacoes.append(RegistroAlocacao(
                equipe=equipe.nome, sala=sala_escolhida.id_sala,
                ocupacao_prevista=taxa_ocup, justificativa=justificativa
            ))

        ocupacao_media = sum(a.ocupacao_prevista for a in alocacoes) / len(alocacoes) if alocacoes else 0

        return {
            "id_execucao": f"exec-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "data_hora": datetime.now().isoformat(),
            "metricas": {
                "equipes_analisadas": len(equipes),
                "equipes_alocadas": len(alocacoes),
                "equipes_sem_sala": len(falhas),
                "ocupacao_media_global": f"{ocupacao_media * 100:.1f}"
            },
            "alocacoes": alocacoes,
            "alertas_excecoes": falhas
        }

def gerar_dashboard_html(resultado):
    """Integração Back-end -> Front-end: Gera a interface visual com os dados da execução"""
    
    # Preparando dados para o gráfico do Front-end
    salas_labels = [a.sala for a in resultado['alocacoes']]
    ocupacao_data = [round(a.ocupacao_prevista * 100, 1) for a in resultado['alocacoes']]
    
    html = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>Dashboard - Gestão de Espaços</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f3f4f6; color: #1f2937; margin: 0; padding: 40px; }}
            .container {{ max-width: 1000px; margin: 0 auto; }}
            .header {{ margin-bottom: 30px; }}
            .kpi-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 30px; }}
            .card {{ background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }}
            .kpi-title {{ font-size: 14px; color: #6b7280; text-transform: uppercase; font-weight: bold; margin-bottom: 10px; }}
            .kpi-value {{ font-size: 32px; font-weight: 800; color: #3b82f6; margin: 0; }}
            .alert-value {{ color: #ef4444; }}
            .justificativas li {{ margin-bottom: 10px; line-height: 1.5; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Painel Integrado de Alocação (MVP)</h1>
                <p>Execução: {resultado['id_execucao']} | Data: {resultado['data_hora']}</p>
            </div>

            <div class="kpi-grid">
                <div class="card">
                    <div class="kpi-title">Ocupação Média Global</div>
                    <div class="kpi-value">{resultado['metricas']['ocupacao_media_global']}%</div>
                </div>
                <div class="card">
                    <div class="kpi-title">Equipes Alocadas</div>
                    <div class="kpi-value">{resultado['metricas']['equipes_alocadas']} / {resultado['metricas']['equipes_analisadas']}</div>
                </div>
                <div class="card border-red">
                    <div class="kpi-title">Exceções / Sem Sala</div>
                    <div class="kpi-value alert-value">{resultado['metricas']['equipes_sem_sala']}</div>
                </div>
            </div>

            <div class="card" style="margin-bottom: 30px;">
                <h2 style="margin-top: 0;">Gráfico de Ocupação por Sala</h2>
                <canvas id="graficoOcupacao" height="80"></canvas>
            </div>

            <div class="card">
                <h2 style="margin-top: 0;">Governança e Explicabilidade</h2>
                <ul class="justificativas">
    """
    
    for aloc in resultado['alocacoes']:
        html += f"<li><strong>Equipe {aloc.equipe} -> Sala {aloc.sala}:</strong> {aloc.justificativa}</li>"
        
    for falha in resultado['alertas_excecoes']:
        html += f"<li style='color: #ef4444;'><strong>ALERTA ({falha.equipe}):</strong> {falha.motivo}</li>"
        
    html += f"""
                </ul>
            </div>
        </div>

        <script>
            const ctx = document.getElementById('graficoOcupacao');
            new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: {json.dumps(salas_labels)},
                    datasets: [{{
                        label: 'Ocupação (%)',
                        data: {json.dumps(ocupacao_data)},
                        backgroundColor: '#3b82f6',
                        borderRadius: 4
                    }}]
                }},
                options: {{ scales: {{ y: {{ beginAtZero: true, max: 100 }} }} }}
            }});
        </script>
    </body>
    </html>
    """
    
    with open("dashboard.html", "w", encoding="utf-8") as file:
        file.write(html)
    print("✅ Integração concluída! Arquivo 'dashboard.html' gerado com os dados do Back-end.")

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
        Equipe(id_equipe="E4", nome="Equipe Delta", tamanho=92)
    ]

    motor = MotorAlocacao(salas=salas_predio)
    resultado = motor.executar(equipes=equipes_demanda)
    
    # Executa a geração do dashboard integrado
    gerar_dashboard_html(resultado)