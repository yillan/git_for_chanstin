from PIL import Image
import os
import sys

def remove_white_bg(input_path, output_path, threshold=235):
    """
    去除纯色（白色）背景，生成透明背景的 PNG
    """
    try:
        img = Image.open(input_path).convert("RGBA")
    except FileNotFoundError:
        print(f"找不到图片 {input_path}，请确保你已经将新图片保存到了这个文件夹！")
        return
    except Exception as e:
        print(f"读取图片失败: {e}")
        return

    print("正在处理白底背景，生成透明人物...")
    datas = img.getdata()

    new_data = []
    for item in datas:
        # 如果 RGB 值都大于阈值，说明是白色或近似白色，将其设为完全透明
        if item[0] > threshold and item[1] > threshold and item[2] > threshold:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)

    img.putdata(new_data)
    img.save(output_path, "PNG")
    print(f"处理成功！已经生成透明背景的人物图片: {output_path}")

if __name__ == "__main__":
    # 处理角色图片
    if os.path.exists("origin.jpg"):
        remove_white_bg("origin.jpg", "character.png")
    elif os.path.exists("origin.png"):
        remove_white_bg("origin.png", "character.png")
    else:
        print("未找到角色原图 (origin.jpg 或 origin.png)，跳过角色处理。")
        
    # 处理障碍物图片
    if os.path.exists("obstacle_origin.jpg"):
        remove_white_bg("obstacle_origin.jpg", "obstacle.png")
    elif os.path.exists("obstacle_origin.png"):
        remove_white_bg("obstacle_origin.png", "obstacle.png")
    else:
        print("未找到障碍物原图 (obstacle_origin.jpg 或 obstacle_origin.png)，跳过障碍物处理。")