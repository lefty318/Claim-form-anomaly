import React from 'react';
import { useQuery } from 'react-query';
import {
  ChartBarIcon,
  ExclamationTriangleIcon,
  ShieldCheckIcon,
  CurrencyDollarIcon,
  ClockIcon,
  TrendingUpIcon,
  TrendingDownIcon,
  EyeIcon
} from '@heroicons/react/24/outline';

import Layout from '../components/Layout';
import MetricCard from '../components/MetricCard';
import AnomalyTrendsChart from '../components/charts/AnomalyTrendsChart';
import FraudDistributionChart from '../components/charts/FraudDistributionChart';
import ProviderRiskChart from '../components/charts/ProviderRiskChart';
import RecentAlerts from '../components/RecentAlerts';
import LoadingSpinner from '../components/LoadingSpinner';
import { api } from '../services/api';

const Dashboard = () => {
  // Fetch dashboard overview data
  const { data: overview, isLoading: overviewLoading } = useQuery(
    'dashboard-overview',
    () => api.get('/dashboard/overview'),
    {
      refetchInterval: 30000, // Refetch every 30 seconds
    }
  );

  // Fetch anomaly trends
  const { data: trends, isLoading: trendsLoading } = useQuery(
    'anomaly-trends',
    () => api.get('/dashboard/charts/anomaly-trends?days=30&granularity=daily'),
    {
      refetchInterval: 60000, // Refetch every minute
    }
  );

  // Fetch fraud distribution
  const { data: fraudDistribution, isLoading: fraudLoading } = useQuery(
    'fraud-distribution',
    () => api.get('/dashboard/charts/fraud-distribution?days=30'),
    {
      refetchInterval: 300000, // Refetch every 5 minutes
    }
  );

  // Fetch provider risk data
  const { data: providerRisk, isLoading: providerLoading } = useQuery(
    'provider-risk',
    () => api.get('/dashboard/charts/provider-risk?limit=10'),
    {
      refetchInterval: 300000, // Refetch every 5 minutes
    }
  );

  // Fetch recent alerts
  const { data: alerts, isLoading: alertsLoading } = useQuery(
    'recent-alerts',
    () => api.get('/dashboard/alerts/recent?limit=10'),
    {
      refetchInterval: 10000, // Refetch every 10 seconds
    }
  );

  if (overviewLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <LoadingSpinner size="lg" />
        </div>
      </Layout>
    );
  }

  const metrics = [
    {
      title: 'Total Claims',
      value: overview?.total_claims?.toLocaleString() || '0',
      icon: ChartBarIcon,
      color: 'blue',
      change: '+12%',
      changeType: 'positive'
    },
    {
      title: 'Anomalies Detected',
      value: overview?.anomalies_detected?.toLocaleString() || '0',
      icon: ExclamationTriangleIcon,
      color: 'yellow',
      change: '+8%',
      changeType: 'positive'
    },
    {
      title: 'Fraud Cases',
      value: overview?.fraud_cases?.toLocaleString() || '0',
      icon: ShieldCheckIcon,
      color: 'red',
      change: '-3%',
      changeType: 'negative'
    },
    {
      title: 'Potential Savings',
      value: `$${overview?.potential_savings?.toLocaleString() || '0'}`,
      icon: CurrencyDollarIcon,
      color: 'green',
      change: '+15%',
      changeType: 'positive'
    },
    {
      title: 'Processing Time',
      value: `${overview?.processing_time || 0}s`,
      icon: ClockIcon,
      color: 'purple',
      change: '-5%',
      changeType: 'positive'
    },
    {
      title: 'Model Accuracy',
      value: `${((overview?.model_accuracy || 0) * 100).toFixed(1)}%`,
      icon: TrendingUpIcon,
      color: 'indigo',
      change: '+2%',
      changeType: 'positive'
    }
  ];

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="md:flex md:items-center md:justify-between">
          <div className="flex-1 min-w-0">
            <h2 className="text-2xl font-bold leading-7 text-gray-900 sm:text-3xl sm:truncate">
              Dashboard
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Medical Claims Anomaly Detection System
            </p>
          </div>
          <div className="mt-4 flex md:mt-0 md:ml-4">
            <button
              type="button"
              className="btn-primary"
              onClick={() => window.location.reload()}
            >
              <EyeIcon className="h-4 w-4 mr-2" />
              Refresh
            </button>
          </div>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {metrics.map((metric, index) => (
            <MetricCard key={index} {...metric} />
          ))}
        </div>

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Anomaly Trends Chart */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">
                Anomaly Trends (30 Days)
              </h3>
            </div>
            <div className="card-body">
              {trendsLoading ? (
                <div className="flex items-center justify-center h-64">
                  <LoadingSpinner />
                </div>
              ) : (
                <AnomalyTrendsChart data={trends} />
              )}
            </div>
          </div>

          {/* Fraud Distribution Chart */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">
                Fraud Distribution
              </h3>
            </div>
            <div className="card-body">
              {fraudLoading ? (
                <div className="flex items-center justify-center h-64">
                  <LoadingSpinner />
                </div>
              ) : (
                <FraudDistributionChart data={fraudDistribution} />
              )}
            </div>
          </div>
        </div>

        {/* Provider Risk and Alerts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Provider Risk Chart */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">
                Top Risk Providers
              </h3>
            </div>
            <div className="card-body">
              {providerLoading ? (
                <div className="flex items-center justify-center h-64">
                  <LoadingSpinner />
                </div>
              ) : (
                <ProviderRiskChart data={providerRisk} />
              )}
            </div>
          </div>

          {/* Recent Alerts */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">
                Recent Alerts
              </h3>
            </div>
            <div className="card-body">
              {alertsLoading ? (
                <div className="flex items-center justify-center h-64">
                  <LoadingSpinner />
                </div>
              ) : (
                <RecentAlerts data={alerts} />
              )}
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">
              Quick Actions
            </h3>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <button
                onClick={() => window.location.href = '/upload'}
                className="btn-primary"
              >
                Upload Claims
              </button>
              <button
                onClick={() => window.location.href = '/anomaly-detection'}
                className="btn-secondary"
              >
                Run Detection
              </button>
              <button
                onClick={() => window.location.href = '/reports'}
                className="btn-secondary"
              >
                Generate Report
              </button>
              <button
                onClick={() => window.location.href = '/claims'}
                className="btn-secondary"
              >
                View Claims
              </button>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default Dashboard;

