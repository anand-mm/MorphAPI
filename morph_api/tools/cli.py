import click
import yaml
import os
import sys
from pydantic import ValidationError
from morph_api.core.models import GlobalConfig

@click.group()
def cli():
    """MorphAPI CLI Tools"""
    pass

@cli.command()
@click.argument("config_path", type=click.Path(exists=True))
def validate(config_path):
    """Validate a MorphAPI configuration file."""
    click.echo(f"🔍 Validating: {config_path}")
    
    try:
        with open(config_path, "r") as f:
            content = yaml.safe_load(f)
            
        if not content:
            click.echo("⚠️  File is empty.")
            return

        # Validate against Pydantic Model
        config = GlobalConfig(**content)
        
        click.echo("✅ Configuration is VALID.")
        click.echo(f"   Found {len(config.endpoints)} endpoints.")
        
    except ValidationError as e:
        click.echo("❌ Configuration is INVALID.")
        for err in e.errors():
            loc = " -> ".join(str(l) for l in err['loc'])
            msg = err['msg']
            click.echo(f"   - {loc}: {msg}")
        sys.exit(1)
        
    except Exception as e:
        click.echo(f"❌ Unexpected Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    cli()
