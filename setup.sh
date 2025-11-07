#!/bin/bash
# Sonicre Quick Setup Script

set -e

echo "🎵 Sonicre MVP - Quick Setup"
echo "=============================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.12+ first."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Navigate to backend directory
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt

echo "✓ Dependencies installed"
echo ""

# Copy .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "✓ .env created (please edit with your settings)"
else
    echo "✓ .env already exists"
fi

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py migrate

echo "✓ Migrations completed"
echo ""

# Initialize system config
echo "⚙️  Initializing system configuration..."
python manage.py init_config

echo ""

# Seed learning materials
echo "📚 Seeding learning materials..."
python manage.py seed_materials

echo ""

# Check if superuser exists
echo "👤 Checking for superuser..."
SUPERUSER_EXISTS=$(python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); print(User.objects.filter(is_superuser=True).exists())")

if [ "$SUPERUSER_EXISTS" = "False" ]; then
    echo "📝 Creating superuser..."
    echo "Please enter superuser credentials:"
    python manage.py createsuperuser
else
    echo "✓ Superuser already exists"
fi

echo ""
echo "=============================="
echo "✅ Setup completed successfully!"
echo ""
echo "🚀 To start the development server:"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python manage.py runserver"
echo ""
echo "🌐 Access points:"
echo "   - API: http://localhost:8000/api/"
echo "   - Admin: http://localhost:8000/admin/"
echo ""
echo "⚠️  Don't forget to:"
echo "   1. Edit .env with your configuration"
echo "   2. Set musicapi_api_key in Admin panel"
echo ""
