#!/usr/bin/env python3
"""
Verificador de seguridad para scripts Lua
Analiza código en busca de patrones maliciosos y descargas externas
"""

import re
from typing import List, Dict, Tuple
from pathlib import Path

class LuaSecurityChecker:
    """Verificador de seguridad para código Lua"""
    
    # Patrones sospechosos comunes
    SUSPICIOUS_PATTERNS = [
        (r'loadstring\s*\([^)]*HttpGet[^)]*\)', 'Descarga y ejecución de código externo'),
        (r'HttpGetAsync?\s*\([^)]*["\']https?://[^"\']+["\']', 'Descarga HTTP de recursos externos'),
        (r'game:HttpGet\s*\([^)]*["\']https?://[^"\']+["\']', 'Descarga HTTP desde el juego'),
        (r'loadstring\s*\([^)]*\)\s*\(\)', 'Ejecución de código dinámico'),
        (r'--\[\[.*?\]\]', 'Código comentado en bloque (posible ofuscación)'),
        (r'string\.char\s*\([^)]+\)', 'Construcción de strings con char (posible ofuscación)'),
        (r'getfenv\s*\([^)]*\)', 'Acceso al entorno de funciones'),
        (r'setfenv\s*\([^)]*\)', 'Modificación del entorno de funciones'),
        (r'getgenv\s*\([^)]*\)', 'Acceso al entorno global'),
        (r'pcall\s*\([^)]*loadstring', 'Ejecución protegida de código dinámico'),
    ]
    
    # URLs conocidas como seguras (whitelist)
    SAFE_URLS = [
        'sirius.menu',
        'raw.githubusercontent.com',
        'pastebin.com',
        'hastebin.com',
    ]
    
    # URLs sospechosas conocidas (blacklist)
    MALICIOUS_URLS = [
        'pastebin.com/raw/',
        'discord.com/api/webhooks',
        'webhook',
    ]
    
    def __init__(self):
        self.warnings = []
        self.errors = []
        self.urls_found = []
        self.security_score = 100  # 100 = seguro, 0 = muy peligroso
    
    def check_code(self, code: str) -> Dict:
        """Analiza el código Lua en busca de problemas de seguridad"""
        self.warnings = []
        self.errors = []
        self.urls_found = []
        self.security_score = 100
        
        # Buscar URLs
        url_pattern = r'https?://[^\s"\'\)]+'
        urls = re.findall(url_pattern, code)
        self.urls_found = urls
        
        # Verificar cada patrón sospechoso
        for pattern, description in self.SUSPICIOUS_PATTERNS:
            matches = re.finditer(pattern, code, re.IGNORECASE | re.DOTALL)
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                context = self._get_context(code, match.start(), match.end())
                
                # Determinar severidad
                if 'HttpGet' in match.group() or 'loadstring' in match.group():
                    severity = 'HIGH'
                    self.errors.append({
                        'line': line_num,
                        'pattern': description,
                        'code': match.group(),
                        'context': context,
                        'severity': severity
                    })
                    self.security_score -= 20
                else:
                    severity = 'MEDIUM'
                    self.warnings.append({
                        'line': line_num,
                        'pattern': description,
                        'code': match.group(),
                        'context': context,
                        'severity': severity
                    })
                    self.security_score -= 5
        
        # Verificar URLs encontradas
        for url in urls:
            url_clean = url.rstrip('"\')\'')
            
            # Verificar blacklist
            is_malicious = any(mal_url in url_clean.lower() for mal_url in self.MALICIOUS_URLS)
            if is_malicious:
                self.errors.append({
                    'line': 0,
                    'pattern': 'URL potencialmente maliciosa detectada',
                    'code': url_clean,
                    'context': '',
                    'severity': 'CRITICAL'
                })
                self.security_score -= 30
            
            # Verificar si está en whitelist
            is_safe = any(safe_url in url_clean.lower() for safe_url in self.SAFE_URLS)
            if not is_safe and url_clean.startswith('http'):
                self.warnings.append({
                    'line': 0,
                    'pattern': 'URL externa no verificada',
                    'code': url_clean,
                    'context': '',
                    'severity': 'MEDIUM'
                })
                self.security_score -= 10
        
        # Asegurar que el score no sea negativo
        self.security_score = max(0, self.security_score)
        
        return {
            'safe': len(self.errors) == 0,
            'security_score': self.security_score,
            'errors': self.errors,
            'warnings': self.warnings,
            'urls_found': self.urls_found,
            'summary': self._generate_summary()
        }
    
    def _get_context(self, code: str, start: int, end: int, context_lines: int = 2) -> str:
        """Obtiene el contexto alrededor de una coincidencia"""
        lines = code.split('\n')
        match_line = code[:start].count('\n')
        
        start_line = max(0, match_line - context_lines)
        end_line = min(len(lines), match_line + context_lines + 1)
        
        context = []
        for i in range(start_line, end_line):
            prefix = '>>> ' if i == match_line else '    '
            context.append(f"{prefix}{i+1}: {lines[i]}")
        
        return '\n'.join(context)
    
    def _generate_summary(self) -> str:
        """Genera un resumen del análisis"""
        if len(self.errors) == 0 and len(self.warnings) == 0:
            return "✅ Código limpio - No se detectaron problemas de seguridad"
        
        summary_parts = []
        
        if len(self.errors) > 0:
            summary_parts.append(f"❌ {len(self.errors)} error(es) crítico(s) encontrado(s)")
        
        if len(self.warnings) > 0:
            summary_parts.append(f"⚠️  {len(self.warnings)} advertencia(s) encontrada(s)")
        
        if self.urls_found:
            summary_parts.append(f"🔗 {len(self.urls_found)} URL(s) externa(s) detectada(s)")
        
        return " | ".join(summary_parts)
    
    def print_report(self, report: Dict):
        """Imprime un reporte formateado del análisis"""
        try:
            from colorama import Fore, Style
        except ImportError:
            # Si colorama no está disponible, usar códigos ANSI simples
            class Fore:
                CYAN = '\033[96m'
                GREEN = '\033[92m'
                YELLOW = '\033[93m'
                RED = '\033[91m'
                WHITE = '\033[97m'
            class Style:
                RESET_ALL = '\033[0m'
        
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"  REPORTE DE SEGURIDAD")
        print(f"{'='*60}{Style.RESET_ALL}\n")
        
        # Score de seguridad
        score = report['security_score']
        if score >= 80:
            color = Fore.GREEN
            status = "SEGURO"
        elif score >= 50:
            color = Fore.YELLOW
            status = "ADVERTENCIA"
        else:
            color = Fore.RED
            status = "PELIGROSO"
        
        print(f"{Fore.WHITE}Estado:{Style.RESET_ALL} {color}{status}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Puntuación de seguridad:{Style.RESET_ALL} {color}{score}/100{Style.RESET_ALL}\n")
        
        # Errores críticos
        if report['errors']:
            print(f"{Fore.RED}❌ ERRORES CRÍTICOS:{Style.RESET_ALL}")
            for i, error in enumerate(report['errors'], 1):
                print(f"\n{Fore.RED}Error {i}:{Style.RESET_ALL} {error['pattern']}")
                print(f"{Fore.YELLOW}Línea {error['line']}:{Style.RESET_ALL}")
                print(f"{Fore.WHITE}{error['context']}{Style.RESET_ALL}")
        
        # Advertencias
        if report['warnings']:
            print(f"\n{Fore.YELLOW}⚠️  ADVERTENCIAS:{Style.RESET_ALL}")
            for i, warning in enumerate(report['warnings'], 1):
                print(f"\n{Fore.YELLOW}Advertencia {i}:{Style.RESET_ALL} {warning['pattern']}")
                if warning['line'] > 0:
                    print(f"{Fore.YELLOW}Línea {warning['line']}:{Style.RESET_ALL}")
                if warning['context']:
                    print(f"{Fore.WHITE}{warning['context']}{Style.RESET_ALL}")
        
        # URLs encontradas
        if report['urls_found']:
            print(f"\n{Fore.CYAN}🔗 URLs ENCONTRADAS:{Style.RESET_ALL}")
            for url in report['urls_found']:
                url_clean = url.rstrip('"\')\'')
                is_safe = any(safe_url in url_clean.lower() for safe_url in self.SAFE_URLS)
                color = Fore.GREEN if is_safe else Fore.YELLOW
                print(f"  {color}{url_clean}{Style.RESET_ALL}")
        
        # Resumen
        print(f"\n{Fore.CYAN}{report['summary']}{Style.RESET_ALL}\n")
        
        return report['safe']

def main():
    """Función principal para verificar un archivo"""
    import sys
    
    if len(sys.argv) < 2:
        print("Uso: python3 security_checker.py <archivo.lua>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    checker = LuaSecurityChecker()
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            code = f.read()
        
        report = checker.check_code(code)
        safe = checker.print_report(report)
        
        sys.exit(0 if safe else 1)
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

