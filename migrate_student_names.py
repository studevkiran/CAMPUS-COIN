from app import app, db
from models import User


def migrate_student_names():
    name_map = {
        'Student 1': 'KIRAN',
        'Student 2': 'Vidyashree C',
        'Student 3': 'Sunil V',
        'Student 4': 'Kushal',
        'Student 5': 'Rudani Jay Kumar',
    }

    with app.app_context():
        print('🔄 Migrating student names...')

        for old_name, new_name in name_map.items():
            existing_old = User.query.filter_by(username=old_name, role='student').first()
            existing_new = User.query.filter_by(username=new_name).first()

            if existing_old and not existing_new:
                existing_old.username = new_name
                print(f'   ✅ {old_name} -> {new_name}')
            elif existing_old and existing_new:
                print(f'   ⚠️ Skipped {old_name}: {new_name} already exists')
            else:
                print(f'   ℹ️ {old_name} not found (already migrated or never created)')

        db.session.commit()
        print('✅ Student name migration complete!')


if __name__ == '__main__':
    migrate_student_names()
