import React from 'react';
import Layout from '../components/Layout';

const Upload = () => {
  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">File Upload</h2>
          <p className="mt-1 text-sm text-gray-500">
            Upload medical claims data in various formats
          </p>
        </div>
        
        <div className="card">
          <div className="card-body">
            <p className="text-gray-500">File upload interface coming soon...</p>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default Upload;
