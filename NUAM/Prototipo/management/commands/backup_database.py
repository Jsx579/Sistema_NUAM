"""
Comando de Django para realizar backup automático de la base de datos
Uso: python manage.py backup_database
"""
import os
import datetime
import subprocess
import logging
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Crear backup de la base de datos PostgreSQL'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            type=str,
            default=None,
            help='Directorio donde guardar el backup'
        )
        parser.add_argument(
            '--compress',
            action='store_true',
            help='Comprimir el archivo de backup'
        )
        parser.add_argument(
            '--cleanup',
            action='store_true',
            help='Eliminar backups antiguos'
        )
        parser.add_argument(
            '--email-report',
            action='store_true',
            help='Enviar reporte por email'
        )

    def handle(self, *args, **options):
        try:
            # Configurar directorio de backup
            backup_dir = self._get_backup_directory(options['output_dir'])
            
            # Crear backup
            backup_file = self._create_backup(backup_dir, options['compress'])
            
            # Limpiar backups antiguos si se solicita
            if options['cleanup']:
                self._cleanup_old_backups(backup_dir)
            
            # Enviar reporte por email si se solicita
            if options['email_report']:
                self._send_email_report(backup_file, True)
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ Backup creado exitosamente: {backup_file}')
            )
            
        except Exception as e:
            error_msg = f'❌ Error creando backup: {str(e)}'
            logger.error(error_msg, exc_info=True)
            
            if options['email_report']:
                self._send_email_report(None, False, str(e))
            
            raise CommandError(error_msg)

    def _get_backup_directory(self, custom_dir):
        """Obtener directorio de backup"""
        if custom_dir:
            backup_dir = Path(custom_dir)
        else:
            backup_dir = getattr(settings, 'BACKUP_DIRECTORY', Path(settings.BASE_DIR) / 'backups')
        
        # Crear directorio si no existe
        backup_dir = Path(backup_dir)
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        return backup_dir

    def _create_backup(self, backup_dir, compress=False):
        """Crear backup de PostgreSQL"""
        db_config = settings.DATABASES['default']
        
        # Generar nombre del archivo
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"nuam_backup_{timestamp}.sql"
        
        if compress:
            filename += '.gz'
        
        backup_file = backup_dir / filename
        
        # Construir comando pg_dump
        cmd = [
            'pg_dump',
            '--host', db_config['HOST'],
            '--port', str(db_config['PORT']),
            '--username', db_config['USER'],
            '--dbname', db_config['NAME'],
            '--no-password',
            '--verbose',
            '--clean',
            '--no-acl',
            '--no-owner'
        ]
        
        if compress:
            cmd.extend(['--compress', '9'])
        
        # Configurar variables de entorno
        env = os.environ.copy()
        env['PGPASSWORD'] = db_config['PASSWORD']
        
        # Ejecutar backup
        self.stdout.write(f'🔄 Creando backup de la base de datos...')
        
        with open(backup_file, 'wb') as f:
            result = subprocess.run(
                cmd,
                stdout=f,
                stderr=subprocess.PIPE,
                env=env,
                timeout=300  # 5 minutos timeout
            )
        
        if result.returncode != 0:
            error_output = result.stderr.decode('utf-8')
            raise CommandError(f'pg_dump falló: {error_output}')
        
        # Verificar que el archivo se creó correctamente
        if not backup_file.exists() or backup_file.stat().st_size == 0:
            raise CommandError('El archivo de backup está vacío o no se creó')
        
        # Log del backup
        file_size = backup_file.stat().st_size / (1024 * 1024)  # MB
        logger.info(f'Backup creado: {backup_file} ({file_size:.2f} MB)')
        
        return backup_file

    def _cleanup_old_backups(self, backup_dir):
        """Eliminar backups antiguos"""
        retention_days = getattr(settings, 'BACKUP_RETENTION_DAYS', 30)
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=retention_days)
        
        deleted_count = 0
        total_size_deleted = 0
        
        for backup_file in backup_dir.glob('nuam_backup_*.sql*'):
            file_time = datetime.datetime.fromtimestamp(backup_file.stat().st_mtime)
            
            if file_time < cutoff_date:
                file_size = backup_file.stat().st_size
                backup_file.unlink()
                deleted_count += 1
                total_size_deleted += file_size
                
                logger.info(f'Backup eliminado: {backup_file}')
        
        if deleted_count > 0:
            size_mb = total_size_deleted / (1024 * 1024)
            self.stdout.write(
                f'🗑️  Eliminados {deleted_count} backups antiguos ({size_mb:.2f} MB liberados)'
            )

    def _send_email_report(self, backup_file, success, error_msg=None):
        """Enviar reporte por email"""
        try:
            if success:
                subject = '✅ Backup de NUAM completado exitosamente'
                file_size = backup_file.stat().st_size / (1024 * 1024)
                message = f"""
Backup de la base de datos NUAM completado exitosamente.

Detalles:
- Archivo: {backup_file.name}
- Tamaño: {file_size:.2f} MB
- Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Ubicación: {backup_file.parent}

El backup se ha guardado correctamente y está listo para uso.
                """
            else:
                subject = '❌ Error en backup de NUAM'
                message = f"""
Error al crear backup de la base de datos NUAM.

Error: {error_msg}
Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Por favor revise los logs del sistema para más detalles.
                """
            
            # Configurar destinatarios (desde settings o variable de entorno)
            recipients = getattr(settings, 'BACKUP_EMAIL_RECIPIENTS', [])
            if not recipients:
                recipients = os.environ.get('BACKUP_EMAIL_RECIPIENTS', '').split(',')
                recipients = [email.strip() for email in recipients if email.strip()]
            
            if recipients:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=recipients,
                    fail_silently=False
                )
                
                self.stdout.write('📧 Reporte enviado por email')
            
        except Exception as e:
            logger.error(f'Error enviando email de reporte: {e}')
            self.stdout.write(
                self.style.WARNING(f'⚠️  No se pudo enviar reporte por email: {e}')
            )