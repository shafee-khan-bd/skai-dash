#!/usr/bin/env python3
"""
Cloud Deployment System for SKAI-DASH
Handles deployment to various cloud platforms and containerization
"""

import json
import os
import yaml
import zipfile
import shutil
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import subprocess

class CloudDeployment:
    """Cloud deployment system for SKAI-DASH applications"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.deployments_dir = Path("data/deployments")
        self.deployments_dir.mkdir(parents=True, exist_ok=True)
        
        # Deployment templates
        self.deployment_templates = self._initialize_templates()
    
    def _initialize_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize deployment templates for different platforms"""
        return {
            'streamlit_cloud': {
                'name': 'Streamlit Cloud',
                'description': 'Deploy to Streamlit Cloud',
                'requirements': ['requirements.txt', 'packages.txt'],
                'config_files': ['streamlit_config.toml'],
                'entry_point': 'main_app.py'
            },
            'docker': {
                'name': 'Docker Container',
                'description': 'Deploy as Docker container',
                'requirements': ['Dockerfile', 'requirements.txt'],
                'config_files': ['docker-compose.yml'],
                'entry_point': 'main_app.py'
            },
            'heroku': {
                'name': 'Heroku',
                'description': 'Deploy to Heroku',
                'requirements': ['requirements.txt', 'Procfile', 'runtime.txt'],
                'config_files': ['app.json'],
                'entry_point': 'main_app.py'
            },
            'aws_lambda': {
                'name': 'AWS Lambda',
                'description': 'Deploy to AWS Lambda',
                'requirements': ['lambda_function.py', 'requirements.txt'],
                'config_files': ['lambda_config.json'],
                'entry_point': 'lambda_function.py'
            }
        }
    
    def create_deployment_package(self, 
                                 dashboard_code: str,
                                 deployment_type: str,
                                 app_name: str,
                                 metadata: Dict[str, Any]) -> str:
        """Create deployment package for specified platform"""
        
        if deployment_type not in self.deployment_templates:
            raise ValueError(f"Unsupported deployment type: {deployment_type}")
        
        template = self.deployment_templates[deployment_type]
        
        # Create deployment directory
        deployment_id = f"{deployment_type}_{app_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        deployment_dir = self.deployments_dir / deployment_id
        deployment_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate deployment files
        self._generate_deployment_files(deployment_dir, template, dashboard_code, app_name, metadata)
        
        # Create deployment package
        package_path = deployment_dir / f"{deployment_id}.zip"
        self._create_package(deployment_dir, package_path)
        
        return str(package_path)
    
    def _generate_deployment_files(self, 
                                  deployment_dir: Path,
                                  template: Dict[str, Any],
                                  dashboard_code: str,
                                  app_name: str,
                                  metadata: Dict[str, Any]):
        """Generate all necessary deployment files"""
        
        # Create main application file
        main_app_content = self._generate_main_app_file(dashboard_code, app_name)
        main_app_file = deployment_dir / template['entry_point']
        with open(main_app_file, 'w', encoding='utf-8') as f:
            f.write(main_app_content)
        
        # Generate requirements.txt
        requirements_file = deployment_dir / "requirements.txt"
        self._generate_requirements_file(requirements_file)
        
        # Generate platform-specific files
        if 'streamlit_cloud' in template['name'].lower():
            self._generate_streamlit_cloud_files(deployment_dir, app_name)
        elif 'docker' in template['name'].lower():
            self._generate_docker_files(deployment_dir, app_name)
        elif 'heroku' in template['name'].lower():
            self._generate_heroku_files(deployment_dir, app_name)
        elif 'lambda' in template['name'].lower():
            self._generate_lambda_files(deployment_dir, app_name, dashboard_code)
        
        # Generate deployment metadata
        deployment_metadata = {
            'deployment_id': deployment_dir.name,
            'app_name': app_name,
            'deployment_type': template['name'],
            'created_at': datetime.now().isoformat(),
            'metadata': metadata,
            'files': list(template['requirements']) + list(template['config_files'])
        }
        
        metadata_file = deployment_dir / "deployment_metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(deployment_metadata, f, indent=2)
    
    def _generate_main_app_file(self, dashboard_code: str, app_name: str) -> str:
        """Generate main application file"""
        return f'''#!/usr/bin/env python3
"""
{app_name} - Deployed SKAI-DASH Application
Generated on {datetime.now().isoformat()}
"""

import streamlit as st
import sys
import os
import pandas as pd
from typing import Dict, Any, Optional

# Configure Streamlit
st.set_page_config(
    page_title="{app_name}",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application entry point"""
    st.title("{app_name}")
    st.markdown("---")
    
    # Execute the generated dashboard code
    try:
        # Create a safe execution environment
        exec_globals = {{
            'st': st,
            'pd': pd,
            'np': __import__('numpy'),
            'plotly': __import__('plotly'),
            'plotly.express': __import__('plotly.express')
        }}
        
        # Execute the dashboard code
{dashboard_code}
        
    except Exception as e:
        st.error(f"Error executing dashboard: {{e}}")
        st.code(dashboard_code, language='python')

if __name__ == "__main__":
    main()
'''
    
    def _generate_requirements_file(self, requirements_file: Path):
        """Generate requirements.txt file"""
        requirements = [
            "streamlit>=1.28.0",
            "pandas>=1.5.0",
            "numpy>=1.21.0",
            "plotly>=5.0.0",
            "seaborn>=0.11.0",
            "openpyxl>=3.0.0",
            "xlrd>=2.0.0",
            "pyyaml>=6.0",
            "requests>=2.28.0"
        ]
        
        with open(requirements_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(requirements))
    
    def _generate_streamlit_cloud_files(self, deployment_dir: Path, app_name: str):
        """Generate Streamlit Cloud specific files"""
        
        # Generate streamlit config
        config_content = f'''[global]
developmentMode = false

[server]
headless = true
port = 8501
enableCORS = false

[browser]
gatherUsageStats = false
'''
        
        config_file = deployment_dir / "streamlit_config.toml"
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        # Generate packages.txt for system dependencies
        packages_file = deployment_dir / "packages.txt"
        with open(packages_file, 'w', encoding='utf-8') as f:
            f.write("# System packages for Streamlit Cloud\n")
    
    def _generate_docker_files(self, deployment_dir: Path, app_name: str):
        """Generate Docker deployment files"""
        
        # Generate Dockerfile
        dockerfile_content = f'''FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    build-essential \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Run the application
CMD ["streamlit", "run", "main_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
'''
        
        dockerfile = deployment_dir / "Dockerfile"
        with open(dockerfile, 'w', encoding='utf-8') as f:
            f.write(dockerfile_content)
        
        # Generate docker-compose.yml
        compose_content = f'''version: '3.8'

services:
  {app_name.lower().replace(' ', '_')}:
    build: .
    ports:
      - "8501:8501"
    environment:
      - PYTHONPATH=/app
    volumes:
      - ./data:/app/data
    restart: unless-stopped
'''
        
        compose_file = deployment_dir / "docker-compose.yml"
        with open(compose_file, 'w', encoding='utf-8') as f:
            f.write(compose_content)
    
    def _generate_heroku_files(self, deployment_dir: Path, app_name: str):
        """Generate Heroku deployment files"""
        
        # Generate Procfile
        procfile_content = "web: streamlit run main_app.py --server.port=$PORT --server.address=0.0.0.0"
        procfile = deployment_dir / "Procfile"
        with open(procfile, 'w', encoding='utf-8') as f:
            f.write(procfile_content)
        
        # Generate runtime.txt
        runtime_content = "python-3.9.16"
        runtime_file = deployment_dir / "runtime.txt"
        with open(runtime_file, 'w', encoding='utf-8') as f:
            f.write(runtime_content)
        
        # Generate app.json
        app_config = {
            "name": app_name,
            "description": f"SKAI-DASH application: {app_name}",
            "repository": "",
            "logo": "",
            "keywords": ["streamlit", "data-visualization", "ai"],
            "success_url": "/",
            "buildpacks": [
                {
                    "url": "heroku/python"
                }
            ],
            "formation": {
                "web": {
                    "quantity": 1,
                    "size": "basic"
                }
            }
        }
        
        app_json = deployment_dir / "app.json"
        with open(app_json, 'w', encoding='utf-8') as f:
            json.dump(app_config, f, indent=2)
    
    def _generate_lambda_files(self, deployment_dir: Path, app_name: str, dashboard_code: str):
        """Generate AWS Lambda deployment files"""
        
        # Generate lambda function
        lambda_content = f'''import json
import base64
from io import StringIO
import pandas as pd

def lambda_handler(event, context):
    """
    AWS Lambda handler for {app_name}
    """
    
    try:
        # Parse the event
        http_method = event.get('httpMethod', 'GET')
        
        if http_method == 'GET':
            # Return the dashboard HTML (simplified)
            dashboard_html = generate_dashboard_html()
            
            return {{
                'statusCode': 200,
                'headers': {{
                    'Content-Type': 'text/html',
                    'Access-Control-Allow-Origin': '*'
                }},
                'body': dashboard_html
            }}
        
        elif http_method == 'POST':
            # Handle data processing requests
            body = json.loads(event.get('body', '{{}}'))
            result = process_data_request(body)
            
            return {{
                'statusCode': 200,
                'headers': {{
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                }},
                'body': json.dumps(result)
            }}
        
        else:
            return {{
                'statusCode': 405,
                'body': json.dumps({{'error': 'Method not allowed'}})
            }}
    
    except Exception as e:
        return {{
            'statusCode': 500,
            'body': json.dumps({{'error': str(e)}})
        }}

def generate_dashboard_html():
    """Generate dashboard HTML"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>{app_name}</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    </head>
    <body>
        <h1>{app_name}</h1>
        <div id="plotly-div"></div>
        <script>
            // Simplified dashboard implementation
            console.log('Dashboard loaded');
        </script>
    </body>
    </html>
    """

def process_data_request(body):
    """Process data analysis requests"""
    # Simplified data processing
    return {{"status": "processed", "data": body}}
'''
        
        lambda_file = deployment_dir / "lambda_function.py"
        with open(lambda_file, 'w', encoding='utf-8') as f:
            f.write(lambda_content)
        
        # Generate Lambda configuration
        lambda_config = {
            "function_name": app_name.lower().replace(' ', '-'),
            "runtime": "python3.9",
            "handler": "lambda_function.lambda_handler",
            "timeout": 30,
            "memory_size": 512,
            "environment": {
                "PYTHONPATH": "/var/task"
            }
        }
        
        config_file = deployment_dir / "lambda_config.json"
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(lambda_config, f, indent=2)
    
    def _create_package(self, source_dir: Path, package_path: Path):
        """Create deployment package zip file"""
        with zipfile.ZipFile(package_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in source_dir.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(source_dir)
                    zipf.write(file_path, arcname)
    
    def deploy_to_streamlit_cloud(self, package_path: str, app_name: str) -> Dict[str, Any]:
        """Deploy to Streamlit Cloud (requires manual upload)"""
        return {
            'status': 'ready_for_upload',
            'platform': 'Streamlit Cloud',
            'package_path': package_path,
            'app_name': app_name,
            'instructions': [
                f"1. Go to https://share.streamlit.io/",
                f"2. Upload the package: {package_path}",
                f"3. Set app name to: {app_name}",
                f"4. Deploy the application"
            ]
        }
    
    def deploy_to_docker(self, package_path: str, app_name: str) -> Dict[str, Any]:
        """Deploy using Docker"""
        try:
            # Extract package
            extract_dir = self.deployments_dir / f"{app_name}_extracted"
            with zipfile.ZipFile(package_path, 'r') as zipf:
                zipf.extractall(extract_dir)
            
            # Build Docker image
            build_result = subprocess.run(
                ['docker', 'build', '-t', app_name.lower().replace(' ', '-'), '.'],
                cwd=extract_dir,
                capture_output=True,
                text=True
            )
            
            if build_result.returncode == 0:
                return {
                    'status': 'success',
                    'platform': 'Docker',
                    'image_name': app_name.lower().replace(' ', '-'),
                    'run_command': f'docker run -p 8501:8501 {app_name.lower().replace(" ", "-")}'
                }
            else:
                return {
                    'status': 'error',
                    'platform': 'Docker',
                    'error': build_result.stderr
                }
        
        except Exception as e:
            return {
                'status': 'error',
                'platform': 'Docker',
                'error': str(e)
            }
    
    def get_deployment_status(self, deployment_id: str) -> Dict[str, Any]:
        """Get status of a deployment"""
        deployment_dir = self.deployments_dir / deployment_id
        
        if not deployment_dir.exists():
            return {'status': 'not_found'}
        
        metadata_file = deployment_dir / "deployment_metadata.json"
        if metadata_file.exists():
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            metadata['status'] = 'ready'
            return metadata
        
        return {'status': 'incomplete'}
    
    def list_deployments(self) -> List[Dict[str, Any]]:
        """List all deployments"""
        deployments = []
        
        for deployment_dir in self.deployments_dir.iterdir():
            if deployment_dir.is_dir():
                status = self.get_deployment_status(deployment_dir.name)
                deployments.append(status)
        
        return deployments
