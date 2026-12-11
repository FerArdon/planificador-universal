import json
import csv
import os
from datetime import datetime
import xlsxwriter
from database import Tarea, Finanza, User
from utils.currency import format_money

# xhtml2pdf se importa solo cuando se necesita (lazy import) porque depende de
# reportlab.graphics.barcode que puede no estar instalado completamente.

class ExportService:
    @staticmethod
    def to_json(data, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, default=str)
        return filename

    @staticmethod
    def to_csv(headers, rows, filename):
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        return filename

    @staticmethod
    def to_excel(headers, rows, filename):
        workbook = xlsxwriter.Workbook(filename)
        worksheet = workbook.add_worksheet()
        
        # Formatos
        header_format = workbook.add_format({'bold': True, 'bg_color': '#D4AF37', 'color': 'white'})
        
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)
            
        for row_idx, row in enumerate(rows):
            for col_idx, value in enumerate(row):
                worksheet.write(row_idx + 1, col_idx, str(value))
        
        workbook.close()
        return filename

    @staticmethod
    def to_pdf(html_content, filename):
        # weasyprint requiere GTK en Windows (no disponible) — se usa xhtml2pdf directamente
        try:
            from xhtml2pdf import pisa
            with open(filename, "w+b") as result_file:
                pisa_status = pisa.CreatePDF(html_content, dest=result_file)
            return not pisa_status.err
        except Exception as ex:
            print(f"[ExportService] PDF no disponible: {ex}")
            return False

    @staticmethod
    def generate_executive_report(user, stats_data, filename="Reporte_Ejecutivo.pdf"):
        # Template HTML profesional
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: 'Helvetica', sans-serif; color: #333; }}
                .header {{ background-color: #1a1a2e; color: #D4AF37; padding: 30px; text-align: center; }}
                .logo {{ font-size: 24px; font-weight: bold; border-bottom: 2px solid #D4AF37; }}
                .section {{ padding: 20px; border-bottom: 1px solid #eee; }}
                .metric-card {{ display: inline-block; width: 30%; padding: 10px; background: #f9f9f9; border-radius: 5px; margin: 5px; }}
                .table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                .table th, .table td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                .table th {{ background-color: #f2f2f2; }}
                .recommendation {{ background-color: #e8f4fd; border-left: 5px solid #2196F3; padding: 15px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="logo">PLANIFICADOR UNIVERSAL - REPORTE EJECUTIVO</div>
                <p>Preparado para: {user.full_name}</p>
                <p>Fecha: {datetime.now().strftime('%d/%m/%Y')}</p>
            </div>
            
            <div class="section">
                <h2>Resumen de Métricas Clave</h2>
                <div class="metric-card">
                    <b>Tareas Completadas</b><br/>
                    <span style="font-size: 20px; color: #27AE60;">{stats_data['tasks_done']}</span>
                </div>
                <div class="metric-card">
                    <b>Foco de Trabajo</b><br/>
                    <span style="font-size: 20px; color: #2980B9;">{stats_data['pomo_hours']} hrs</span>
                </div>
                <div class="metric-card">
                    <b>Balance Financiero</b><br/>
                    <span style="font-size: 20px; color: { '#27AE60' if stats_data['balance'] >= 0 else '#C0392B' };">{format_money(stats_data['balance'], user)}</span>
                </div>
            </div>

            <div class="section">
                <h2>Recomendaciones Accionables</h2>
                <div class="recommendation">
                    {stats_data['recommendation']}
                </div>
            </div>
            
            <div style="text-align: center; font-size: 10px; color: #888; margin-top: 50px;">
                Praxis PRO - Generado Automáticamente por IA
            </div>
        </body>
        </html>
        """
        return ExportService.to_pdf(html, filename)
