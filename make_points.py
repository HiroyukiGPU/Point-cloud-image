from PIL import Image
from collections import deque
import argparse
import json
import random

def is_whiteish(pixel, white_threshold, light_threshold, saturation_threshold, alpha_threshold):
    r, g, b, a = pixel

    if a <= alpha_threshold:
        return True

    mx = max(r, g, b)
    mn = min(r, g, b)

    if r >= white_threshold and g >= white_threshold and b >= white_threshold:
        return True

    if mx >= light_threshold and mx - mn <= saturation_threshold:
        return True

    return False

def is_light_edge(pixel, alpha_threshold):
    r, g, b, a = pixel

    if a <= alpha_threshold:
        return True

    mx = max(r, g, b)
    mn = min(r, g, b)

    return mx >= 218 and mx - mn <= 55

def make_background_mask(img, white_threshold, light_threshold, saturation_threshold, alpha_threshold, expand_count):
    w, h = img.size
    px = img.load()
    mask = bytearray(w * h)
    q = deque()

    def push(x, y):
        i = y * w + x
        if mask[i]:
            return
        if is_whiteish(px[x, y], white_threshold, light_threshold, saturation_threshold, alpha_threshold):
            mask[i] = 1
            q.append((x, y))

    for x in range(w):
        push(x, 0)
        push(x, h - 1)

    for y in range(h):
        push(0, y)
        push(w - 1, y)

    while q:
        x, y = q.popleft()

        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if nx < 0 or nx >= w or ny < 0 or ny >= h:
                continue

            i = ny * w + nx

            if mask[i]:
                continue

            if is_whiteish(px[nx, ny], white_threshold, light_threshold, saturation_threshold, alpha_threshold):
                mask[i] = 1
                q.append((nx, ny))

    for _ in range(expand_count):
        new_mask = bytearray(mask)

        for y in range(h):
            for x in range(w):
                i = y * w + x

                if mask[i]:
                    continue

                near_background = False

                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if nx < 0 or nx >= w or ny < 0 or ny >= h:
                        continue

                    if mask[ny * w + nx]:
                        near_background = True
                        break

                if near_background and is_light_edge(px[x, y], alpha_threshold):
                    new_mask[i] = 1

        mask = new_mask

    return mask

def image_to_points(
    image_path,
    output_path,
    step,
    point_size,
    alpha_threshold,
    white_threshold,
    light_threshold,
    saturation_threshold,
    expand_count,
    remove_all_white,
    max_points
):
    img = Image.open(image_path).convert("RGBA")
    w, h = img.size
    px = img.load()

    background_mask = make_background_mask(
        img,
        white_threshold,
        light_threshold,
        saturation_threshold,
        alpha_threshold,
        expand_count
    )

    points = []

    for y in range(0, h, step):
        for x in range(0, w, step):
            i = y * w + x
            r, g, b, a = px[x, y]

            if background_mask[i]:
                continue

            if a <= alpha_threshold:
                continue

            if remove_all_white and is_whiteish(
                px[x, y],
                white_threshold,
                light_threshold,
                saturation_threshold,
                alpha_threshold
            ):
                continue

            points.append({
                "x": x,
                "y": y,
                "size": point_size,
                "color": f"rgb({r},{g},{b})",
                "alpha": round(a / 255, 3)
            })

    if max_points > 0 and len(points) > max_points:
        points = random.sample(points, max_points)

    data = {
        "width": w,
        "height": h,
        "points": points
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

    print(f"saved: {output_path}")
    print(f"points: {len(points)}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image")
    parser.add_argument("-o", "--output", default="points.json")
    parser.add_argument("--step", type=int, default=4)
    parser.add_argument("--size", type=float, default=1.8)
    parser.add_argument("--alpha", type=int, default=18)
    parser.add_argument("--white", type=int, default=235)
    parser.add_argument("--light", type=int, default=242)
    parser.add_argument("--saturation", type=int, default=34)
    parser.add_argument("--expand", type=int, default=2)
    parser.add_argument("--remove-all-white", action="store_true")
    parser.add_argument("--max-points", type=int, default=0)
    args = parser.parse_args()

    image_to_points(
        args.image,
        args.output,
        args.step,
        args.size,
        args.alpha,
        args.white,
        args.light,
        args.saturation,
        args.expand,
        args.remove_all_white,
        args.max_points
    )

if __name__ == "__main__":
    main()