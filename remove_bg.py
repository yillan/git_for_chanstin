import sys

try:
    from rembg import remove
    from PIL import Image
except ImportError:
    print("请先安装 rembg 和 Pillow 库：")
    print("python -m pip install rembg Pillow")
    sys.exit(1)

def extract_character(input_path, output_path):
    print(f"正在读取图片: {input_path} ...")
    try:
        input_image = Image.open(input_path)
    except FileNotFoundError:
        print(f"找不到图片 {input_path}！请确保你已经将图片保存在这个文件夹里。")
        return
    except Exception as e:
        print(f"读取图片失败: {e}")
        return

    print("正在努力抠图中，请稍候（第一次运行可能会下载模型，需要几分钟）...")
    try:
        output_image = remove(input_image)
        output_image.save(output_path)
        print(f"人物提取成功！已经保存为: {output_path}")
        print("现在你可以运行 python game.py，游戏里的人物就会是去掉背景的透明小女孩啦！")
    except Exception as e:
        print(f"处理失败: {e}")

if __name__ == "__main__":
    # 假设你保存的原图名字叫 origin.png 或者 origin.jpg
    # 这里我们优先检查 origin.jpg，如果不行再试试 origin.png
    import os
    if os.path.exists("origin.jpg"):
        extract_character("origin.jpg", "character.png")
    elif os.path.exists("origin.png"):
        extract_character("origin.png", "character.png")
    else:
        print("请把你发给我的那张图片保存到这个文件夹里，并命名为 origin.jpg 或 origin.png，然后再运行这个脚本！")