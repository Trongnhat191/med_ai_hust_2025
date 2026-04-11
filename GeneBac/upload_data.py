import modal
import os

# Tạo Image với các thư viện cần thiết
image = modal.Image.debian_slim().pip_install("gdown").apt_install("unzip")

volume = modal.Volume.from_name("med-ai-data", create_if_missing=True)
app = modal.App("setup-data")

@app.function(
    image=image, # Sử dụng image đã cấu hình
    volumes={"/mnt/data": volume},
    timeout=3600
)
def upload_and_unzip():
    zip_path = "/mnt/data/input_data_antibiotic_resistance_prediction_mtb_cryptic.zip"
    
    print("🚀 Đang tải file zip từ Google Drive...")
    # Thêm -O để chỉ định chính xác đường dẫn lưu
    exit_code = os.system(f"gdown 1b8CgpIhaVQfyxqA6D3z05mNqsHeJW5T0 -O {zip_path}")
    
    if exit_code != 0:
        print("❌ Lỗi: Không thể tải file từ Google Drive.")
        return

    print("📦 Đang giải nén dữ liệu...")
    os.system(f"unzip -o {zip_path} -d /mnt/data/")
    
    # Kiểm tra file tồn tại trước khi xóa để tránh lỗi
    if os.path.exists(zip_path):
        print("Cleaning up...")
        os.remove(zip_path)
    
    volume.commit()
    print("✅ Hoàn thành!")

if __name__ == "__main__":
    with app.run():
        upload_and_unzip.remote()