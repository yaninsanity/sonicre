"""
Management command to seed learning materials
"""
from django.core.management.base import BaseCommand
from learning_material.models import LearningCategory, LearningMaterial


class Command(BaseCommand):
    help = 'Seed database with sample learning materials'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Creating learning categories...')
        
        categories_data = [
            {
                'name': 'Rock',
                'description': 'Rock music theory and techniques',
                'icon': '🎸'
            },
            {
                'name': 'Jazz',
                'description': 'Jazz improvisation and harmony',
                'icon': '🎷'
            },
            {
                'name': 'Electronic',
                'description': 'Electronic music production',
                'icon': '🎹'
            },
            {
                'name': 'Classical',
                'description': 'Classical music composition',
                'icon': '🎻'
            },
            {
                'name': 'General',
                'description': 'General music theory',
                'icon': '📚'
            },
        ]
        
        for cat_data in categories_data:
            category, created = LearningCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'description': cat_data['description'],
                    'icon': cat_data['icon']
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created: {category.name}')
            else:
                self.stdout.write(f'  - Exists: {category.name}')
        
        self.stdout.write('\nCreating sample materials...')
        
        # Rock materials
        rock = LearningCategory.objects.get(name='Rock')
        rock_materials = [
            {
                'title': 'Power Chords Fundamentals',
                'content': 'Power chords are the foundation of rock guitar. Learn the basic shapes...',
                'difficulty_level': 1,
                'order': 1
            },
            {
                'title': 'Rock Rhythm Patterns',
                'content': 'Common rhythm patterns in rock music: straight 8ths, 16th note patterns...',
                'difficulty_level': 2,
                'order': 2
            },
        ]
        
        for mat_data in rock_materials:
            material, created = LearningMaterial.objects.get_or_create(
                category=rock,
                title=mat_data['title'],
                defaults={
                    'content_type': 'text',
                    'content': mat_data['content'],
                    'difficulty_level': mat_data['difficulty_level'],
                    'order': mat_data['order']
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created: {material.title}')
        
        # General materials
        general = LearningCategory.objects.get(name='General')
        general_materials = [
            {
                'title': 'Music Theory Basics',
                'content': 'Understanding scales, chords, and basic harmony...',
                'difficulty_level': 1,
                'order': 1
            },
        ]
        
        for mat_data in general_materials:
            material, created = LearningMaterial.objects.get_or_create(
                category=general,
                title=mat_data['title'],
                defaults={
                    'content_type': 'text',
                    'content': mat_data['content'],
                    'difficulty_level': mat_data['difficulty_level'],
                    'order': mat_data['order']
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created: {material.title}')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Seeding completed!'))
