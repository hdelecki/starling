# import typer
# from typer import Option
# import yaml
# from pathlib import Path
# from starling.camera import Camera
# from starling.config import Config
# from starling.pantilt import pantilt_control

# app = typer.Typer()


# @app.command()
# def capture(
#     config_path: str = Option(
#         str(Path(__file__).parent / 'config' / 'default.yaml'),
#         help="Path to the configuration file"
#     )
# ):
#     """Capture a single image using the configured camera."""
#     config = Config(config_path)
#     camera = Camera(config.camera)
#     camera.start()
#     filename = camera.capture(config.output_dir)
#     camera.stop()
#     typer.echo(f"Image saved to {filename}")


# @app.command()
# def pantilt(reset: bool = True):
#     """Launch the pan/tilt keyboard controller."""
#     pantilt_control(reset=reset)


# @app.command()
# def main():
#     """Entry point for running the CLI."""
#     typer.echo("Running main")
#     return


# if __name__ == "__main__":
#     app()


import typer
from pathlib import Path
from omegaconf import OmegaConf
from starling.camera import Camera
from starling import pantilt

app = typer.Typer()


@app.callback()
def main(ctx: typer.Context,
         config_path: str = typer.Option("starling/config/config.yaml"),
         overrides: list[str] = typer.Option([], "--override", "-o", help="Override config values, e.g. camera.controls.ExposureTime=5000000")):

    cfg = OmegaConf.load(config_path)
    if overrides:
        override_conf = OmegaConf.from_dotlist(overrides)
        cfg = OmegaConf.merge(cfg, override_conf)

    ctx.obj = cfg


@app.command()
def capture(ctx: typer.Context):
    """Capture a single image using the configured camera."""
    config = ctx.obj
    camera_config = OmegaConf.to_container(config.camera)
    camera = Camera(camera_config)

    out_dir = Path(config.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    camera.start()
    filename = camera.capture(out_dir)
    camera.stop()
    typer.echo(f"Image saved to {filename}")


@app.command()
def pantilt_control(reset: bool = typer.Option(True, help="Reset pan/tilt position")):
    """Launch the pan/tilt keyboard controller."""
    pantilt.pantilt_control(reset=reset)




if __name__ == "__main__":
    app()