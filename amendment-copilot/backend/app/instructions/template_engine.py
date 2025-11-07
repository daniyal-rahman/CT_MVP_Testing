# Purpose: Template renderer for instruction generation
# CRITICAL: Use Jinja2 templates for system-specific instructions

from jinja2 import Environment, FileSystemLoader, Template
from typing import Dict, Any, Optional
from pathlib import Path
import os

class TemplateEngine:
    """Engine for rendering instruction templates"""
    
    def __init__(self):
        # Get template directory
        template_dir = Path(__file__).parent / "templates"
        template_dir.mkdir(exist_ok=True)
        
        # Create Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(str(template_dir)),
            autoescape=True,
            trim_blocks=True,
            lstrip_blocks=True
        )
    
    def render_template(
        self,
        template_name: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Render a template with context
        
        Args:
            template_name: Name of template file (e.g., "medidata_edc.j2")
            context: Dictionary of variables to pass to template
            
        Returns:
            Rendered template string
        """
        try:
            template = self.env.get_template(template_name)
            return template.render(**context)
        except Exception as e:
            raise RuntimeError(f"Failed to render template {template_name}: {e}")
    
    def render_string_template(
        self,
        template_string: str,
        context: Dict[str, Any]
    ) -> str:
        """Render a template from a string"""
        try:
            template = Template(template_string)
            return template.render(**context)
        except Exception as e:
            raise RuntimeError(f"Failed to render string template: {e}")

