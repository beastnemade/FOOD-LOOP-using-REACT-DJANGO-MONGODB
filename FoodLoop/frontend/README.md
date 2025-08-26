# FoodLoop Frontend

A modern React application for connecting restaurants with NGOs to reduce food waste and help communities in need.

## Features

### For Restaurants
- Create and manage food listings
- View and approve/reject food requests from NGOs
- Track donation history and impact
- Manage restaurant profile and information

### For NGOs
- Browse available food donations
- Submit food requests to restaurants
- Track request status and pickup details
- Manage organization profile

### General Features
- User authentication and authorization
- Real-time notifications
- Responsive design for mobile and desktop
- Search and filter functionality
- Transaction tracking and feedback system

## Tech Stack

- **React 19** - Modern React with hooks and functional components
- **React Router DOM** - Client-side routing
- **Tailwind CSS** - Utility-first CSS framework
- **Axios** - HTTP client for API communication
- **Vite** - Fast build tool and development server

## Prerequisites

- Node.js (v18 or higher)
- pnpm (recommended) or npm
- Backend API running on `http://localhost:8000`

## Installation

1. **Clone the repository** (if not already done):
   ```bash
   git clone <repository-url>
   cd FoodLoop/frontend
   ```

2. **Install dependencies**:
   ```bash
   pnpm install
   # or
   npm install
   ```

3. **Start the development server**:
   ```bash
   pnpm dev
   # or
   npm run dev
   ```

4. **Open your browser** and navigate to `http://localhost:5173`

## Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── Navbar.jsx      # Navigation component
│   └── Footer.jsx      # Footer component
├── contexts/           # React contexts
│   └── AuthContext.jsx # Authentication context
├── pages/              # Page components
│   ├── Home.jsx        # Landing page
│   ├── Login.jsx       # Login page
│   ├── Register.jsx    # Registration page
│   ├── Dashboard.jsx   # User dashboard
│   ├── FoodListings.jsx # Browse food listings
│   ├── FoodListingDetail.jsx # Individual listing view
│   ├── CreateListing.jsx # Create new listing
│   ├── MyListings.jsx  # Manage user's listings
│   ├── Requests.jsx    # Manage food requests
│   ├── Transactions.jsx # View transaction history
│   └── Profile.jsx     # User profile management
├── services/           # API services
│   └── api.js         # API configuration and endpoints
├── App.jsx            # Main application component
├── App.css            # Global styles
└── main.jsx          # Application entry point
```

## API Configuration

The frontend is configured to communicate with the Django backend API. The API base URL is set to `http://localhost:8000/api` in `src/services/api.js`.

### Key API Endpoints

- **Authentication**: `/auth/`
- **Food Listings**: `/food-listings/`
- **Restaurants**: `/restaurants/`
- **NGOs**: `/ngos/`
- **Transactions**: `/transactions/`

## Available Scripts

- `pnpm dev` - Start development server
- `pnpm build` - Build for production
- `pnpm preview` - Preview production build
- `pnpm lint` - Run ESLint

## Environment Variables

Create a `.env` file in the frontend directory:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

## User Types

The application supports two main user types:

### Restaurant Users
- Can create food listings
- Can approve/reject NGO requests
- Can manage their restaurant profile
- Can view transaction history

### NGO Users
- Can browse food listings
- Can submit food requests
- Can manage their organization profile
- Can track request status

## Key Features

### Authentication
- JWT-based authentication
- Automatic token refresh
- Protected routes based on user type
- Persistent login state

### Food Listings
- Create detailed food listings with images
- Set expiry times and pickup windows
- Filter and search functionality
- Real-time status updates

### Request Management
- NGOs can request food with custom quantities
- Restaurants can approve/reject requests
- Real-time status tracking
- Communication between parties

### Transaction Tracking
- Complete transaction lifecycle
- Rating and feedback system
- Impact tracking
- Historical data

## Styling

The application uses Tailwind CSS for styling with custom components and utilities defined in `src/App.css`.

### Color Scheme
- **Primary**: Green (#16a34a) - Represents sustainability and growth
- **Secondary**: Gray (#6b7280) - Neutral tones for content
- **Success**: Green variants - For positive actions
- **Warning**: Yellow variants - For pending states
- **Error**: Red variants - For errors and expired items

## Responsive Design

The application is fully responsive and works on:
- Desktop (1024px+)
- Tablet (768px - 1023px)
- Mobile (320px - 767px)

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Development Guidelines

### Code Style
- Use functional components with hooks
- Follow React best practices
- Use meaningful component and variable names
- Add comments for complex logic

### State Management
- Use React Context for global state (authentication)
- Use local state for component-specific data
- Minimize prop drilling

### Error Handling
- Implement proper error boundaries
- Show user-friendly error messages
- Log errors for debugging

## Deployment

### Build for Production
```bash
pnpm build
```

### Deploy to Vercel
1. Connect your repository to Vercel
2. Set environment variables
3. Deploy automatically on push to main branch

### Deploy to Netlify
1. Connect your repository to Netlify
2. Set build command: `pnpm build`
3. Set publish directory: `dist`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For support and questions:
- Check the documentation
- Review existing issues
- Create a new issue with detailed information

## License

This project is licensed under the MIT License.
