import React from 'react';
import Layout from '../components/Layout';

const Claims = () => {
  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Claims Management</h2>
          <p className="mt-1 text-sm text-gray-500">
            View and manage medical claims data
          </p>
        </div>
        
        <div className="card">
          <div className="card-body">
            <p className="text-gray-500">Claims management interface coming soon...</p>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default Claims;
