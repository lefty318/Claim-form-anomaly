import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const ProviderRiskChart = ({ data }) => {
  if (!data || !data.datasets) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-500">
        No data available
      </div>
    );
  }

  // Transform data for Recharts
  const chartData = data.labels?.map((label, index) => ({
    provider: label,
    riskScore: data.datasets[0]?.data[index] || 0,
  })) || [];

  return (
    <div className="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} layout="horizontal">
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            type="number" 
            domain={[0, 1]}
            tick={{ fontSize: 12 }}
            tickFormatter={(value) => (value * 100).toFixed(0) + '%'}
          />
          <YAxis 
            type="category" 
            dataKey="provider" 
            tick={{ fontSize: 12 }}
            width={100}
          />
          <Tooltip 
            labelStyle={{ color: '#374151' }}
            contentStyle={{ 
              backgroundColor: '#f9fafb', 
              border: '1px solid #e5e7eb',
              borderRadius: '6px'
            }}
            formatter={(value) => [(value * 100).toFixed(1) + '%', 'Risk Score']}
          />
          <Bar 
            dataKey="riskScore" 
            fill="#ef4444"
            radius={[0, 4, 4, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default ProviderRiskChart;

