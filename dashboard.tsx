import React, { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Users, Building, AlertTriangle, CheckCircle, Percent } from 'lucide-react';

const mockDadosExecucao = {
  metricas: {
    ocupacao_media_global: 84.5,
    equipes_alocadas: 12,
    equipes_sem_sala: 2,
    salas_ocupadas: 12,
    salas_disponiveis: 5,
    capacidade_total_usada: 450,
    capacidade_total_livre: 120,
    restricoes_violadas: 0,
  },
  ocupacao_por_andar: [
    { andar: '1º Andar', ocupacao: 90 },
    { andar: '2º Andar', ocupacao: 75 },
    { andar: '3º Andar', ocupacao: 88 },
    { andar: '4º Andar', ocupacao: 60 },
    { andar: '5º Andar', ocupacao: 95 },
  ],
  alertas: [
    { equipe: 'Equipe Delta (92 pessoas)', motivo: 'Nenhuma sala disponível com capacidade mínima.' },
    { equipe: 'Treinamento B', motivo: 'Conflito de acessibilidade não resolvido.' }
  ]
};

const CORES_PIE = ['#10b981', '#ef4444']; 

export default function DashboardCoordenador() {
  const { metricas, ocupacao_por_andar, alertas } = mockDadosExecucao;

  const dadosAlocacao = [
    { name: 'Alocadas', value: metricas.equipes_alocadas },
    { name: 'Sem Sala', value: metricas.equipes_sem_sala }
  ];

  return (
    <div className="p-6 bg-gray-50 min-h-screen font-sans">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">Visão Geral do Prédio</h1>
        <p className="text-gray-500">Sistema Inteligente de Gestão de Espaços - Última execução: Hoje, 14:32</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <CardKpi titulo="Ocupação Média" valor={`${metricas.ocupacao_media_global}%`} icone={<Percent className="text-blue-500" />} />
        <CardKpi titulo="Equipes Alocadas" valor={`${metricas.equipes_alocadas} / ${metricas.equipes_alocadas + metricas.equipes_sem_sala}`} icone={<Users className="text-green-500" />} />
        <CardKpi titulo="Salas Disponíveis" valor={metricas.salas_disponiveis} icone={<Building className="text-indigo-500" />} />
        <CardKpi titulo="Restrições Violadas" valor={metricas.restricoes_violadas} icone={metricas.restricoes_violadas === 0 ? <CheckCircle className="text-green-500"/> : <AlertTriangle className="text-red-500" />} alerta={metricas.restricoes_violadas > 0}/>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 lg:col-span-2">
          <h2 className="text-lg font-semibold mb-4 text-gray-700">Ocupação por Andar (%)</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={ocupacao_por_andar}>
                <XAxis dataKey="andar" stroke="#8884d8" />
                <YAxis domain={[0, 100]} />
                <Tooltip cursor={{fill: 'transparent'}} />
                <Bar dataKey="ocupacao" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
          <h2 className="text-lg font-semibold mb-4 text-gray-700">Status de Equipes</h2>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={dadosAlocacao} cx="50%" cy="50%" innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                  {dadosAlocacao.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={CORES_PIE[index % CORES_PIE.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex justify-center gap-4 mt-2 text-sm">
            <span className="flex items-center gap-1"><div className="w-3 h-3 bg-green-500 rounded-full"></div> Sucesso</span>
            <span className="flex items-center gap-1"><div className="w-3 h-3 bg-red-500 rounded-full"></div> Falha</span>
          </div>
        </div>
      </div>

      {alertas.length > 0 && (
        <div className="mt-8 bg-red-50 border-l-4 border-red-500 p-6 rounded-r-xl">
          <h2 className="text-lg font-bold text-red-800 flex items-center gap-2 mb-3">
            <AlertTriangle size={20} /> Equipes Não Alocadas (Intervenção Necessária)
          </h2>
          <ul className="space-y-2">
            {alertas.map((alerta, idx) => (
              <li key={idx} className="text-red-700 text-sm bg-white p-3 rounded shadow-sm">
                <strong>{alerta.equipe}:</strong> {alerta.motivo}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function CardKpi({ titulo, valor, icone, alerta = false }) {
  return (
    <div className={`bg-white p-6 rounded-xl shadow-sm border ${alerta ? 'border-red-400' : 'border-gray-100'} flex items-center justify-between`}>
      <div>
        <p className="text-sm text-gray-500 mb-1">{titulo}</p>
        <p className={`text-2xl font-bold ${alerta ? 'text-red-600' : 'text-gray-800'}`}>{valor}</p>
      </div>
      <div className="p-3 bg-gray-50 rounded-lg">
        {icone}
      </div>
    </div>
  );
}