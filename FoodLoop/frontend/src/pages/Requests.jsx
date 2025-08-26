import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import { foodListingsAPI } from '../services/api';

const Requests = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useNotification();
  const location = useLocation();
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchRequests();
    // Show success message if redirected from successful request
    if (location.state?.message) {
      showSuccess(location.state.message);
    }
  }, [location.state]);

  const fetchRequests = async () => {
    try {
      setLoading(true);
      const response = await foodListingsAPI.getRequests();
      setRequests(response.data.results || []);
    } catch (error) {
      console.error('Error fetching requests:', error);
      setError('Failed to load requests');
      showError('Failed to load requests');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (requestId) => {
    try {
      await foodListingsAPI.approveRequest(requestId);
      setRequests(prev => 
        prev.map(request => 
          request.id === requestId 
            ? { ...request, status: 'approved' }
            : request
        )
      );
      showSuccess('Request approved successfully! The NGO has been notified.');
    } catch (error) {
      console.error('Error approving request:', error);
      const errorMessage = error.response?.data?.message || 'Failed to approve request';
      setError(errorMessage);
      showError(errorMessage);
    }
  };

  const handleReject = async (requestId) => {
    try {
      await foodListingsAPI.rejectRequest(requestId);
      setRequests(prev => 
        prev.map(request => 
          request.id === requestId 
            ? { ...request, status: 'rejected' }
            : request
        )
      );
      showSuccess('Request rejected successfully! The NGO has been notified.');
    } catch (error) {
      console.error('Error rejecting request:', error);
      const errorMessage = error.response?.data?.message || 'Failed to reject request';
      setError(errorMessage);
      showError(errorMessage);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending': return 'text-yellow-600 bg-yellow-100';
      case 'approved': return 'text-green-600 bg-green-100';
      case 'rejected': return 'text-red-600 bg-red-100';
      case 'completed': return 'text-blue-600 bg-blue-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const formatTime = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading requests...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Food Requests</h1>
          <p className="mt-2 text-gray-600">
            {user?.user_type === 'restaurant' 
              ? 'Manage requests from NGOs for your food listings'
              : 'Track your requests for food donations'
            }
          </p>
        </div>

        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md">
            {error}
          </div>
        )}

        {/* Requests */}
        {requests.length > 0 ? (
          <div className="space-y-6">
            {requests.map((request) => (
              <div key={request.id} className="bg-white rounded-lg shadow-md p-6">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">
                      {request.food_listing?.title}
                    </h3>
                    <p className="text-sm text-gray-600">
                      {user?.user_type === 'restaurant' 
                        ? `Requested by ${request.ngo?.organization_name}`
                        : `From ${request.food_listing?.restaurant?.business_name}`
                      }
                    </p>
                  </div>
                  <span className={`px-3 py-1 text-sm font-medium rounded-full ${getStatusColor(request.status)}`}>
                    {request.status}
                  </span>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                  <div>
                    <span className="text-sm font-medium text-gray-500">Quantity Requested</span>
                    <p className="text-sm text-gray-900">{request.requested_quantity} servings</p>
                  </div>
                  <div>
                    <span className="text-sm font-medium text-gray-500">Pickup Time</span>
                    <p className="text-sm text-gray-900">{formatTime(request.pickup_time)}</p>
                  </div>
                  <div>
                    <span className="text-sm font-medium text-gray-500">Requested On</span>
                    <p className="text-sm text-gray-900">{formatTime(request.created_at)}</p>
                  </div>
                </div>

                {request.message && (
                  <div className="mb-4">
                    <span className="text-sm font-medium text-gray-500">Message</span>
                    <p className="text-sm text-gray-900 bg-gray-50 p-3 rounded-md mt-1">
                      {request.message}
                    </p>
                  </div>
                )}

                {request.response_message && (
                  <div className="mb-4">
                    <span className="text-sm font-medium text-gray-500">
                      {user?.user_type === 'restaurant' ? 'Your Response' : 'Restaurant Response'}
                    </span>
                    <p className="text-sm text-gray-900 bg-blue-50 p-3 rounded-md mt-1">
                      {request.response_message}
                    </p>
                  </div>
                )}

                {/* Actions for Restaurant */}
                {user?.user_type === 'restaurant' && request.status === 'pending' && (
                  <div className="flex items-center space-x-4 pt-4 border-t border-gray-200">
                    <button
                      onClick={() => handleApprove(request.id)}
                      className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                    >
                      Approve Request
                    </button>
                    <button
                      onClick={() => handleReject(request.id)}
                      className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                    >
                      Reject Request
                    </button>
                  </div>
                )}

                {/* Status-specific messages */}
                {request.status === 'approved' && (
                  <div className="pt-4 border-t border-gray-200">
                    <div className="flex items-center text-sm text-green-600">
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      {user?.user_type === 'restaurant' 
                        ? 'Request approved! The NGO has been notified.'
                        : 'Your request has been approved! Please pickup at the scheduled time.'
                      }
                    </div>
                  </div>
                )}

                {request.status === 'rejected' && (
                  <div className="pt-4 border-t border-gray-200">
                    <div className="flex items-center text-sm text-red-600">
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                      {user?.user_type === 'restaurant' 
                        ? 'Request rejected. The NGO has been notified.'
                        : 'Your request has been rejected.'
                      }
                    </div>
                  </div>
                )}

                {request.status === 'completed' && (
                  <div className="pt-4 border-t border-gray-200">
                    <div className="flex items-center text-sm text-blue-600">
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      Transaction completed successfully!
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <div className="text-gray-400 mb-4">
              <svg className="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">No requests found</h3>
            <p className="text-gray-600">
              {user?.user_type === 'restaurant' 
                ? 'You haven\'t received any food requests yet.'
                : 'You haven\'t made any food requests yet.'
              }
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Requests; 