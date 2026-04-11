import modal
import os

data_volume = modal.Volume.from_name("med-ai-data")
# Image definition here:
image = (
    modal.Image.from_registry("python:3.12-slim")
    .apt_install("curl", "wget", "git", "unzip")
    .uv_pip_install([
        "torch",
        "pytorch_lightning",
        "typed-argument-parser",
        "dataclasses-json",
        "gffpandas",
        "pyfastx",
        "torch-geometric",
        "gdown",
        "tqdm",
        "pandas",
        "transformers",
        "einops",
        "pyarrow",
        "tensorboardX"
    ])
    .add_local_dir("./", "/root/GeneBac", ignore=['.venv', '__pycache__', 'output_test'])
    # .run_commands(
    # # "git clone https://github.com/Trongnhat191/med_ai_hust_2025.git /root/Med_AI",
    # # "gdown 1b8CgpIhaVQfyxqA6D3z05mNqsHeJW5T0",
    # "unzip input_data_antibiotic_resistance_prediction_mtb_cryptic.zip -d /root/GeneBac/data",
    # )
)

# app = modal.App("notebook-images")
app = modal.App("MedAI-HUST-2025")


@app.function(
        image=image,
        gpu = "T4",
        # mounts=[modal.mount.Mount.from_local_dir("./", remote_path="/root/GeneBac")],
        volumes={"/root/GeneBac/data": data_volume},
        timeout=3600
        )  # You need a Function object to reference the image.

def main():
    os.chdir("/root/GeneBac")
    data_path = "data/input_data_antibiotic_resistance_prediction_mtb_cryptic"
    if not os.path.exists(data_path):
        print("❌ Không tìm thấy data trong Volume! Hãy chạy script upload trước.")
        return
    print("🚀 Hello HUST! Đang chạy training với code mới nhất...")
    cmd = (
        "python -m deep_bac.train_gene_pheno "
        "--test --regression "
        f"--input-dir {data_path} "
        "--output-dir output_test "
        "--ckpt-path files/checkpoints/abr_mtb_regression.ckpt "
        "--batch-size 2 --max-gene-length 512 --num-workers 0 "
        "--use-drug-specific-genes PA_small"
    )
    os.system(cmd)
@app.local_entrypoint()
def local_main():
    main.remote()