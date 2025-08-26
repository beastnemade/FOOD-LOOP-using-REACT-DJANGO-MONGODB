import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import { foodListingsAPI, foodRequestsAPI } from '../services/api';

const FoodListingDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { user } = useAuth();
  const { showSuccess, showError } = useNotification();
  const [listing, setListing] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showRequestForm, setShowRequestForm] = useState(false);
  const [requestForm, setRequestForm] = useState({
    requested_quantity: '',
    pickup_time: '',
    message: ''
  });
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetchListing();
    // Show success message if redirected from successful request
    if (location.state?.message) {
      showSuccess(location.state.message);
    }
  }, [id, location.state]);

  const fetchListing = async () => {
    try {
      setLoading(true);
      const response = await foodListingsAPI.getById(id);
      setListing(response.data);
    } catch (error) {
      console.error('Error fetching listing:', error);
      setError('Failed to load food listing');
      showError('Failed to load food listing');
    } finally {
      setLoading(false);
    }
  };

  const handleRequestSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');

    try {
      const requestData = {
        food_listing: id,
        ...requestForm
      };
      
      await foodRequestsAPI.create(requestData);
      setShowRequestForm(false);
      setRequestForm({ requested_quantity: '', pickup_time: '', message: '' });
      
      // Show success notification
      showSuccess('Food request submitted successfully! The restaurant will be notified.');
      
      // Navigate to requests page
      navigate('/requests');
    } catch (error) {
      console.error('Error submitting request:', error);
      const errorMessage = error.response?.data?.message || 'Failed to submit request';
      setError(errorMessage);
      showError(errorMessage);
    } finally {
      setSubmitting(false);
    }
  };

  const handleChange = (e) => {
    setRequestForm({
      ...requestForm,
      [e.target.name]: e.target.value
    });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading food listing...</p>
        </div>
      </div>
    );
  }

  if (!listing) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Food Listing Not Found</h2>
          <p className="text-gray-600 mb-6">The food listing you're looking for doesn't exist or has been removed.</p>
          <button
            onClick={() => navigate('/food-listings')}
            className="bg-green-600 hover:bg-green-700 text-white px-6 py-2 rounded-md font-medium transition-colors"
          >
            Back to Food Listings
          </button>
        </div>
      </div>
    );
  }

  const formatDateTime = (dateTimeString) => {
    return new Date(dateTimeString).toLocaleString();
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'available':
        return 'bg-green-100 text-green-800';
      case 'reserved':
        return 'bg-yellow-100 text-yellow-800';
      case 'completed':
        return 'bg-blue-100 text-blue-800';
      case 'expired':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Breadcrumb */}
        <nav className="flex mb-8" aria-label="Breadcrumb">
          <ol className="inline-flex items-center space-x-1 md:space-x-3">
            <li className="inline-flex items-center">
              <button
                onClick={() => navigate('/food-listings')}
                className="inline-flex items-center text-sm font-medium text-gray-700 hover:text-green-600"
              >
                <svg className="w-4 h-4 mr-2" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M7.707 14.707a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414l4-4a1 1 0 011.414 1.414L5.414 9H17a1 1 0 110 2H5.414l2.293 2.293a1 1 0 010 1.414z" clipRule="evenodd" />
                </svg>
                Food Listings
              </button>
            </li>
            <li>
              <div className="flex items-center">
                <svg className="w-6 h-6 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clipRule="evenodd" />
                </svg>
                <span className="ml-1 text-sm font-medium text-gray-500 md:ml-2">{listing.title}</span>
              </div>
            </li>
          </ol>
        </nav>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-md overflow-hidden">
              {/* Image */}
              {listing.image && (
                <div className="aspect-w-16 aspect-h-9">
                  <img
                    src={listing.image}
                    alt={listing.title}
                    className="w-full h-64 object-cover"
                  />
                </div>
              )}

              {/* Content */}
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <h1 className="text-3xl font-bold text-gray-900">{listing.title}</h1>
                  <span className={`px-3 py-1 text-sm font-medium rounded-full ${getStatusColor(listing.status)}`}>
                    {listing.status}
                  </span>
                </div>

                <p className="text-gray-600 mb-6">{listing.description}</p>

                {/* Details Grid */}
                <div className="grid grid-cols-2 gap-4 mb-6">
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Food Type</h3>
                    <p className="text-sm text-gray-900 capitalize">{listing.food_type}</p>
                  </div>
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Quantity Available</h3>
                    <p className="text-sm text-gray-900">{listing.quantity} servings</p>
                  </div>
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Expires At</h3>
                    <p className="text-sm text-gray-900">{formatDateTime(listing.expiry_time)}</p>
                  </div>
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Pickup Window</h3>
                    <p className="text-sm text-gray-900">
                      {formatDateTime(listing.pickup_time_start)} - {formatDateTime(listing.pickup_time_end)}
                    </p>
                  </div>
                </div>

                {listing.special_instructions && (
                  <div className="mb-6">
                    <h3 className="text-sm font-medium text-gray-500 mb-2">Special Instructions</h3>
                    <p className="text-sm text-gray-900 bg-gray-50 p-3 rounded-md">
                      {listing.special_instructions}
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="lg:col-span-1">
            {/* Restaurant Info */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Restaurant</h2>
              <div className="space-y-3">
                <div>
                  <h3 className="text-sm font-medium text-gray-500">Name</h3>
                  <p className="text-sm text-gray-900">{listing.restaurant.business_name}</p>
                </div>
                {listing.restaurant.address && (
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Address</h3>
                    <p className="text-sm text-gray-900">{listing.restaurant.address}</p>
                  </div>
                )}
                {listing.restaurant.phone && (
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Phone</h3>
                    <p className="text-sm text-gray-900">{listing.restaurant.phone}</p>
                  </div>
                )}
              </div>
            </div>

            {/* Actions */}
            {user?.user_type === 'ngo' && listing.status === 'available' && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">Request Food</h2>
                {!showRequestForm ? (
                  <button
                    onClick={() => setShowRequestForm(true)}
                    className="w-full bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md font-medium transition-colors"
                  >
                    Request This Food
                  </button>
                ) : (
                  <form onSubmit={handleRequestSubmit} className="space-y-4">
                    {error && (
                      <div className="bg-red-50 border border-red-200 text-red-700 px-3 py-2 rounded-md text-sm">
                        {error}
                      </div>
                    )}
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Quantity Needed (servings)
                      </label>
                      <input
                        type="number"
                        min="1"
                        max={listing.quantity}
                        required
                        value={requestForm.requested_quantity}
                        onChange={(e) => setRequestForm(prev => ({ ...prev, requested_quantity: e.target.value }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Preferred Pickup Time
                      </label>
                      <input
                        type="datetime-local"
                        required
                        value={requestForm.pickup_time}
                        onChange={(e) => setRequestForm(prev => ({ ...prev, pickup_time: e.target.value }))}
                        min={new Date().toISOString().slice(0, 16)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Message (Optional)
                      </label>
                      <textarea
                        rows="3"
                        value={requestForm.message}
                        onChange={(e) => setRequestForm(prev => ({ ...prev, message: e.target.value }))}
                        placeholder="Any special requirements or notes..."
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                      />
                    </div>
                    
                    <div className="flex space-x-3">
                      <button
                        type="submit"
                        disabled={submitting}
                        className="flex-1 bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white px-4 py-2 rounded-md font-medium transition-colors"
                      >
                        {submitting ? 'Submitting...' : 'Submit Request'}
                      </button>
                      <button
                        type="button"
                        onClick={() => setShowRequestForm(false)}
                        className="px-4 py-2 border border-gray-300 text-gray-700 rounded-md font-medium hover:bg-gray-50 transition-colors"
                      >
                        Cancel
                      </button>
                    </div>
                  </form>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default FoodListingDetail; 