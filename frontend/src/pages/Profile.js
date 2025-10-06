import React from 'react';
import Layout from '../components/Layout';

const Profile = () => {
  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">User Profile</h2>
          <p className="mt-1 text-sm text-gray-500">
            Manage your account settings and preferences
          </p>
        </div>
        
        <div className="card">
          <div className="card-body">
            <p className="text-gray-500">Profile management interface coming soon...</p>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default Profile;
