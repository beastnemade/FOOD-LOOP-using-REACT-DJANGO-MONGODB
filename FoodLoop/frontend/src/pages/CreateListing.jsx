import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { foodListingsAPI } from '../services/api';

const CreateListing = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    food_type: 'vegetarian',
    quantity: '',
    expiry_time: '',
    pickup_time_start: '',
    pickup_time_end: '',
    special_instructions: '',
    image: null
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    const { name, value, files } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: files ? files[0] : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const formDataToSend = new FormData();
      
      // Add all form fields to FormData
      Object.keys(formData).forEach(key => {
        if (formData[key] !== null && formData[key] !== '') {
          formDataToSend.append(key, formData[key]);
        }
      });

      console.log('Sending form data:', Object.fromEntries(formDataToSend));
      
      await foodListingsAPI.create(formDataToSend);
      navigate('/my-listings', { 
        state: { message: 'Food listing created successfully!' }
      });
    } catch (error) {
      console.error('Error creating listing:', error);
      if (error.response?.data) {
        console.log('Error response data:', error.response.data);
        
        // Handle different error formats
        if (typeof error.response.data === 'object') {
          if (error.response.data.restaurant) {
            setError(error.response.data.restaurant);
            // If restaurant profile is missing, suggest going to profile page
            if (error.response.data.restaurant.includes('Restaurant profile not found')) {
              setTimeout(() => {
                if (window.confirm('Would you like to complete your restaurant profile first?')) {
                  navigate('/profile');
                }
              }, 2000);
            }
          } else if (error.response.data.message) {
            setError(error.response.data.message);
          } else if (error.response.data.detail) {
            setError(error.response.data.detail);
          } else {
            // Handle field-specific errors
            const fieldErrors = Object.values(error.response.data).flat();
            setError(fieldErrors.join(', '));
          }
        } else {
          setError(error.response.data);
        }
      } else {
        setError('Failed to create listing');
      }
    } finally {
      setLoading(false);
    }
  };

  const getMinDateTime = () => {
    const now = new Date();
    const tomorrow = new Date(now);
    tomorrow.setDate(tomorrow.getDate() + 1);
    return tomorrow.toISOString().slice(0, 16);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Create Food Listing</h1>
          <p className="mt-2 text-gray-600">
            Share your surplus food with NGOs and help reduce food waste
          </p>
        </div>

        {/* Form */}
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Food Details</h2>
          </div>
          
          <form onSubmit={handleSubmit} className="p-6 space-y-6">
            {error && (
              <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md">
                {error}
              </div>
            )}

            {/* Title */}
            <div>
              <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
                Food Title *
              </label>
              <input
                type="text"
                id="title"
                name="title"
                required
                value={formData.title}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                placeholder="e.g., Fresh Vegetable Curry, Bread Rolls, etc."
              />
            </div>

            {/* Description */}
            <div>
              <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
                Description *
              </label>
              <textarea
                id="description"
                name="description"
                required
                rows={4}
                value={formData.description}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                placeholder="Describe the food items, ingredients, and any other relevant details..."
              />
            </div>

            {/* Food Type and Quantity */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label htmlFor="food_type" className="block text-sm font-medium text-gray-700 mb-2">
                  Food Type *
                </label>
                <select
                  id="food_type"
                  name="food_type"
                  required
                  value={formData.food_type}
                  onChange={handleChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                >
                  <option value="vegetarian">Vegetarian</option>
                  <option value="non_vegetarian">Non-Vegetarian</option>
                  <option value="vegan">Vegan</option>
                  <option value="mixed">Mixed</option>
                </select>
              </div>

              <div>
                <label htmlFor="quantity" className="block text-sm font-medium text-gray-700 mb-2">
                  Quantity (servings) *
                </label>
                <input
                  type="number"
                  id="quantity"
                  name="quantity"
                  required
                  min="1"
                  value={formData.quantity}
                  onChange={handleChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                  placeholder="Approximate number of servings"
                />
              </div>
            </div>

            {/* Expiry Time */}
            <div>
              <label htmlFor="expiry_time" className="block text-sm font-medium text-gray-700 mb-2">
                Expiry Date & Time *
              </label>
              <input
                type="datetime-local"
                id="expiry_time"
                name="expiry_time"
                required
                min={getMinDateTime()}
                value={formData.expiry_time}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
              />
              <p className="mt-1 text-sm text-gray-500">
                When will this food expire? NGOs need to know to plan pickup accordingly.
              </p>
            </div>

            {/* Pickup Times */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label htmlFor="pickup_time_start" className="block text-sm font-medium text-gray-700 mb-2">
                  Pickup Start Time *
                </label>
                <input
                  type="datetime-local"
                  id="pickup_time_start"
                  name="pickup_time_start"
                  required
                  min={getMinDateTime()}
                  value={formData.pickup_time_start}
                  onChange={handleChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                />
              </div>

              <div>
                <label htmlFor="pickup_time_end" className="block text-sm font-medium text-gray-700 mb-2">
                  Pickup End Time *
                </label>
                <input
                  type="datetime-local"
                  id="pickup_time_end"
                  name="pickup_time_end"
                  required
                  min={formData.pickup_time_start || getMinDateTime()}
                  value={formData.pickup_time_end}
                  onChange={handleChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                />
              </div>
            </div>

            {/* Special Instructions */}
            <div>
              <label htmlFor="special_instructions" className="block text-sm font-medium text-gray-700 mb-2">
                Special Instructions
              </label>
              <textarea
                id="special_instructions"
                name="special_instructions"
                rows={3}
                value={formData.special_instructions}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                placeholder="Any special handling instructions, storage requirements, or additional notes..."
              />
            </div>

            {/* Image Upload */}
            <div>
              <label htmlFor="image" className="block text-sm font-medium text-gray-700 mb-2">
                Food Image
              </label>
              <div className="mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-gray-300 border-dashed rounded-md">
                <div className="space-y-1 text-center">
                  <svg
                    className="mx-auto h-12 w-12 text-gray-400"
                    stroke="currentColor"
                    fill="none"
                    viewBox="0 0 48 48"
                  >
                    <path
                      d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                      strokeWidth={2}
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                  <div className="flex text-sm text-gray-600">
                    <label
                      htmlFor="image"
                      className="relative cursor-pointer bg-white rounded-md font-medium text-green-600 hover:text-green-500 focus-within:outline-none focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-green-500"
                    >
                      <span>Upload a file</span>
                      <input
                        id="image"
                        name="image"
                        type="file"
                        accept="image/*"
                        onChange={handleChange}
                        className="sr-only"
                      />
                    </label>
                    <p className="pl-1">or drag and drop</p>
                  </div>
                  <p className="text-xs text-gray-500">PNG, JPG, GIF up to 10MB</p>
                </div>
              </div>
              {formData.image && (
                <div className="mt-2">
                  <p className="text-sm text-gray-600">Selected: {formData.image.name}</p>
                </div>
              )}
            </div>

            {/* Submit Buttons */}
            <div className="flex items-center justify-end space-x-4 pt-6 border-t border-gray-200">
              <button
                type="button"
                onClick={() => navigate('/my-listings')}
                className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="px-6 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Creating...' : 'Create Listing'}
              </button>
            </div>
          </form>
        </div>

        {/* Tips */}
        <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-blue-900 mb-3">Tips for a Successful Listing</h3>
          <ul className="space-y-2 text-sm text-blue-800">
            <li>• Provide clear, accurate descriptions of the food items</li>
            <li>• Set realistic pickup times that work for your restaurant</li>
            <li>• Include any dietary restrictions or allergens</li>
            <li>• Upload clear photos to help NGOs make informed decisions</li>
            <li>• Be responsive to requests from NGOs</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default CreateListing; 