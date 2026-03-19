
import datetime
import math
import os

import pandas as pd
from dateutil import parser
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_YOUTUBE = os.path.join(BASE_DIR, "membros_old.csv")
INPUT_EXTERNAL = os.path.join(BASE_DIR, "external_members.csv")
OUTPUT_IMAGE = os.path.join(BASE_DIR, "members_final.jpg")

# --- Canvas ---
IMAGE_WIDTH = 3840
IMAGE_HEIGHT = 2160
JPEG_QUALITY = 95

# --- Visual Style ---
CANVAS_BG = "#EEF2F6"
PANEL_BG = "#FFFFFF"
PANEL_BORDER = "#D8DEE7"
HEADER_BG = "#F7F9FB"
HEADER_BORDER = "#E5EAF0"
TITLE_COLOR = "#0F172A"
SUBTITLE_COLOR = "#64748B"
PRIMARY_TEXT = "#334155"
EMPHASIS_TEXT = "#111827"
SEPARATOR_COLOR = "#E6EBF2"

# --- Layout ---
WINDOW_MARGIN_X = 36
WINDOW_MARGIN_Y = 28
WINDOW_RADIUS = 22
HEADER_HEIGHT = 120
CONTENT_PAD_X = 40
CONTENT_PAD_Y = 36
COLUMN_GAP = 18
MIN_FONT_SIZE = 22
MAX_ROW_HEIGHT = 180
HIGH_COLUMN_COUNT = 1
MIN_LOW_COLUMNS = 4
MAX_LOW_COLUMNS = 7
MIN_COLUMN_WIDTH = 420
BADGE_HEIGHT_RATIO = 0.56
TEXT_VERTICAL_NUDGE = 5
FONT_HEIGHT_RATIO = 0.74
TARGET_UNTRUNCATED_RATIO = 0.88
ESTIMATED_CHAR_WIDTH_FACTOR = 0.68
ESTIMATED_NAME_CHARS = 18
IDEAL_FONT_SIZE = 38
MAX_BASE_FONT_SIZE = 40
ADEPTO_FONT_REDUCTION = 4
MECENATO_FONT_REDUCTION = 2

# --- Font Candidates ---
TITLE_FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
]
NAME_FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
]
HIGHLIGHT_FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
]
EMOJI_FONT_CANDIDATES = [
    "/System/Library/Fonts/Apple Color Emoji.ttc",
]


def get_badge_rank(months):
    if months >= 30:
        return 12
    if months >= 27:
        return 11
    if months >= 24:
        return 10
    if months >= 21:
        return 9
    if months >= 18:
        return 8
    if months >= 15:
        return 7
    if months >= 12:
        return 6
    if months >= 9:
        return 5
    if months >= 6:
        return 4
    if months >= 3:
        return 3
    if months >= 2:
        return 2
    return 1


def calculate_months(start_date_str):
    try:
        start_date = parser.parse(start_date_str)
        now = datetime.datetime.now(start_date.tzinfo) if start_date.tzinfo else datetime.datetime.now()
        years_diff = now.year - start_date.year
        months_diff = now.month - start_date.month
        days_diff = now.day - start_date.day
        total_months = years_diff * 12 + months_diff
        if days_diff < 0:
            total_months -= 1
        return max(0, total_months)
    except Exception:
        return 0


def shorten_name(name, max_length=26):
    name = name.replace("＇", "'").replace("’", "'").replace("‘", "'")
    if len(name) <= max_length:
        return name

    parts = name.split()
    if len(parts) >= 2:
        short_name = f"{parts[0]} {parts[-1]}"
        if len(short_name) <= max_length:
            return short_name
        short_name = f"{parts[0]} {parts[-1][0]}."
        if len(short_name) <= max_length:
            return short_name
    return name[: max_length - 3] + "..."


def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def load_emoji_font(size):
    # Apple Color Emoji has bitmap strikes; larger sizes may fail on some systems.
    clamped_size = max(12, min(int(size), 64))
    for path in EMOJI_FONT_CANDIDATES:
        if not os.path.exists(path):
            continue
        for candidate_size in range(clamped_size, 11, -1):
            try:
                return ImageFont.truetype(path, size=candidate_size, index=0)
            except Exception:
                continue
    return None


def text_size(draw, text, font, embedded_color=False):
    try:
        bbox = draw.textbbox((0, 0), text, font=font, embedded_color=embedded_color)
    except TypeError:
        bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def is_regional_indicator(cp):
    return 0x1F1E6 <= cp <= 0x1F1FF


def is_skin_tone_modifier(cp):
    return 0x1F3FB <= cp <= 0x1F3FF


def is_keycap_base(ch):
    return ch.isdigit() or ch in {"#", "*"}


def is_emoji_codepoint(cp):
    if 0x1F300 <= cp <= 0x1FAFF:
        return True
    if 0x2600 <= cp <= 0x27BF:
        return True
    if is_regional_indicator(cp):
        return True
    return cp in {0x00A9, 0x00AE, 0x203C, 0x2049, 0x2122, 0x2139, 0x3030, 0x303D, 0x3297, 0x3299}


def consume_emoji_cluster(text, start_idx):
    if start_idx >= len(text):
        return None, start_idx

    char = text[start_idx]
    cp = ord(char)

    if is_keycap_base(char):
        idx = start_idx + 1
        if idx < len(text) and ord(text[idx]) == 0xFE0F:
            idx += 1
        if idx < len(text) and ord(text[idx]) == 0x20E3:
            return text[start_idx : idx + 1], idx + 1
        return None, start_idx

    if is_regional_indicator(cp):
        idx = start_idx + 1
        if idx < len(text) and is_regional_indicator(ord(text[idx])):
            idx += 1
        return text[start_idx:idx], idx

    if not is_emoji_codepoint(cp):
        return None, start_idx

    idx = start_idx + 1

    while idx < len(text) and ord(text[idx]) in {0xFE0E, 0xFE0F}:
        idx += 1

    while idx < len(text) and is_skin_tone_modifier(ord(text[idx])):
        idx += 1

    if idx < len(text) and ord(text[idx]) == 0x20E3:
        idx += 1

    while idx < len(text) and ord(text[idx]) == 0x200D:
        idx += 1
        if idx >= len(text):
            break
        idx += 1
        while idx < len(text) and ord(text[idx]) in {0xFE0E, 0xFE0F}:
            idx += 1
        while idx < len(text) and is_skin_tone_modifier(ord(text[idx])):
            idx += 1
        if idx < len(text) and ord(text[idx]) == 0x20E3:
            idx += 1

    return text[start_idx:idx], idx


def split_text_with_emoji(text):
    segments = []
    buffer = []
    idx = 0

    while idx < len(text):
        cluster, next_idx = consume_emoji_cluster(text, idx)
        if cluster:
            if buffer:
                segments.append(("".join(buffer), False))
                buffer = []
            segments.append((cluster, True))
            idx = next_idx
            continue
        buffer.append(text[idx])
        idx += 1

    if buffer:
        segments.append(("".join(buffer), False))
    return segments


def measure_mixed_text_width(draw, text, text_font, emoji_font):
    total_width = 0
    for segment, is_emoji in split_text_with_emoji(text):
        if not segment:
            continue
        if is_emoji and emoji_font is not None:
            seg_width, _ = text_size(draw, segment, emoji_font, embedded_color=True)
        else:
            seg_width, _ = text_size(draw, segment, text_font)
        total_width += seg_width
    return total_width


def draw_mixed_text(draw, x, y, text, text_font, emoji_font, text_color):
    cursor_x = x
    _, text_height = text_size(draw, "Ag", text_font)
    for segment, is_emoji in split_text_with_emoji(text):
        if not segment:
            continue
        if is_emoji and emoji_font is not None:
            seg_w, seg_h = text_size(draw, segment, emoji_font, embedded_color=True)
            emoji_y = y + ((text_height - seg_h) * 0.55)
            draw.text((int(cursor_x), int(emoji_y)), segment, font=emoji_font, embedded_color=True)
            cursor_x += seg_w
        else:
            draw.text((int(cursor_x), int(y)), segment, font=text_font, fill=text_color)
            seg_w, _ = text_size(draw, segment, text_font)
            cursor_x += seg_w
    return cursor_x


def fit_text_to_width(draw, text, font, max_width, measure_fn=None):
    if max_width <= 0:
        return ""
    measure = measure_fn if measure_fn is not None else (lambda value: text_size(draw, value, font)[0])
    if measure(text) <= max_width:
        return text

    ellipsis = "..."
    if measure(ellipsis) > max_width:
        return ""

    low, high = 0, len(text)
    while low < high:
        mid = (low + high + 1) // 2
        candidate = text[:mid] + ellipsis
        if measure(candidate) <= max_width:
            low = mid
        else:
            high = mid - 1
    return text[:low] + ellipsis


def resolve_font_path(candidates):
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def load_font_from_path(font_path, fallback_candidates, size):
    if font_path:
        try:
            return ImageFont.truetype(font_path, size=size)
        except Exception:
            pass
    return load_font(fallback_candidates, size)


def choose_column_layout(high_count, low_count, usable_width, usable_height):
    high_cols = HIGH_COLUMN_COUNT if high_count > 0 else 0

    if low_count <= 0:
        low_candidates = [0]
    else:
        low_min = 1 if low_count < 24 else MIN_LOW_COLUMNS
        low_candidates = list(range(low_min, MAX_LOW_COLUMNS + 1))

    best = None

    for low_cols in low_candidates:
        total_cols = high_cols + low_cols
        if total_cols <= 0:
            continue

        col_width = (usable_width - (COLUMN_GAP * (total_cols - 1))) / total_cols
        if col_width < MIN_COLUMN_WIDTH:
            continue

        rows_high = math.ceil(high_count / high_cols) if high_cols else 0
        rows_low = math.ceil(low_count / low_cols) if low_cols else 0
        max_rows = max(1, rows_high, rows_low)
        row_height = min(MAX_ROW_HEIGHT, usable_height / max_rows)

        badge_estimate = max(16, int(row_height * BADGE_HEIGHT_RATIO))
        text_width = max(40, col_width - badge_estimate - 12)
        width_estimated_font = text_width / (ESTIMATED_NAME_CHARS * ESTIMATED_CHAR_WIDTH_FACTOR)
        height_estimated_font = row_height * 0.74
        estimated_font = min(width_estimated_font, height_estimated_font)
        score = (-abs(estimated_font - IDEAL_FONT_SIZE) * 1000) + (col_width * 0.25)

        if best is None or score > best["score"]:
            best = {
                "high_cols": high_cols,
                "low_cols": low_cols,
                "total_cols": total_cols,
                "col_width": col_width,
                "row_height": row_height,
                "score": score,
            }

    if best is not None:
        return best

    fallback_low_cols = 4 if low_count > 0 else 0
    total_cols = max(1, high_cols + fallback_low_cols)
    col_width = (usable_width - (COLUMN_GAP * (total_cols - 1))) / total_cols
    rows_high = math.ceil(high_count / high_cols) if high_cols else 0
    rows_low = math.ceil(low_count / fallback_low_cols) if fallback_low_cols else 0
    max_rows = max(1, rows_high, rows_low)
    row_height = min(MAX_ROW_HEIGHT, usable_height / max_rows)
    return {
        "high_cols": high_cols,
        "low_cols": fallback_low_cols,
        "total_cols": total_cols,
        "col_width": col_width,
        "row_height": row_height,
        "score": 0,
    }


def optimize_base_font_size(draw, names, row_height, col_width, badge_width):
    if not names:
        return max(MIN_FONT_SIZE, int(row_height * 0.70))

    font_path = resolve_font_path(NAME_FONT_CANDIDATES)
    text_width_limit = max(80, int(col_width - badge_width - 12))
    min_size = MIN_FONT_SIZE
    max_size = min(MAX_BASE_FONT_SIZE, max(MIN_FONT_SIZE, int(row_height * 0.90)))
    best_size = min_size

    while min_size <= max_size:
        candidate_size = (min_size + max_size) // 2
        font = load_font_from_path(font_path, NAME_FONT_CANDIDATES, candidate_size)
        emoji_font = load_emoji_font(candidate_size)
        _, text_h = text_size(draw, "Ag", font)

        if text_h > (row_height * FONT_HEIGHT_RATIO):
            max_size = candidate_size - 1
            continue

        fits = 0
        for member_name in names:
            text_w = measure_mixed_text_width(draw, member_name, font, emoji_font)
            if text_w <= text_width_limit:
                fits += 1

        fit_ratio = fits / len(names)
        if fit_ratio >= TARGET_UNTRUNCATED_RATIO:
            best_size = candidate_size
            min_size = candidate_size + 1
        else:
            max_size = candidate_size - 1

    return max(MIN_FONT_SIZE, best_size)


def load_members():
    data_frames = []

    if os.path.exists(INPUT_YOUTUBE):
        try:
            df_yt = pd.read_csv(INPUT_YOUTUBE)
            level_map = {"Adepto": 1, "Mecenato": 2, "1": 1, "2": 2}
            df_yt_processed = pd.DataFrame(
                {
                    "name": df_yt["Member"],
                    "start_date": df_yt["Last update timestamp"],
                    "level": df_yt["Current level"].map(level_map).fillna(1).astype(int),
                }
            )
            data_frames.append(df_yt_processed)
            print(f"Loaded {len(df_yt_processed)} members from {os.path.basename(INPUT_YOUTUBE)}")
        except Exception as exc:
            print(f"Error loading {os.path.basename(INPUT_YOUTUBE)}: {exc}")

    if os.path.exists(INPUT_EXTERNAL):
        try:
            df_ext = pd.read_csv(INPUT_EXTERNAL)
            data_frames.append(df_ext)
            print(f"Loaded {len(df_ext)} members from {os.path.basename(INPUT_EXTERNAL)}")
        except Exception as exc:
            print(f"Error loading {os.path.basename(INPUT_EXTERNAL)}: {exc}")

    if not data_frames:
        return []

    full_df = pd.concat(data_frames, ignore_index=True)
    processed_members = []
    for _, row in full_df.iterrows():
        name = str(row.get("name", ""))
        start_date = str(row.get("start_date", ""))
        try:
            level = int(row.get("level", 1))
        except Exception:
            level = 1

        months = calculate_months(start_date)
        processed_members.append(
            {
                "name": shorten_name(name),
                "full_name": name,
                "level": level,
                "badge_rank": get_badge_rank(months),
                "months": months,
            }
        )

    processed_members.sort(key=lambda m: (-m["badge_rank"], m["name"].lower()))
    return processed_members


def load_badges(target_height):
    badges = {}
    if target_height <= 0:
        return badges

    for rank in range(1, 13):
        badge_path = os.path.join(BASE_DIR, f"book{rank}.png")
        if not os.path.exists(badge_path):
            continue
        try:
            badge_icon = Image.open(badge_path).convert("RGBA")
            src_w, src_h = badge_icon.size
            target_w = int(src_w * (target_height / src_h))
            badges[rank] = badge_icon.resize((target_w, target_height), Image.Resampling.LANCZOS)
        except Exception:
            continue
    return badges


def draw_panel_frame(img, draw, window_rect):
    wx, wy, ww, wh = window_rect

    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle(
        [wx + 14, wy + 18, wx + ww + 14, wy + wh + 18],
        radius=WINDOW_RADIUS + 2,
        fill=(15, 23, 42, 36),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(20))
    img.alpha_composite(shadow)

    draw.rounded_rectangle([wx, wy, wx + ww, wy + wh], radius=WINDOW_RADIUS, fill=PANEL_BG, outline=PANEL_BORDER, width=2)
    draw.rounded_rectangle(
        [wx + 2, wy + 2, wx + ww - 2, wy + HEADER_HEIGHT + WINDOW_RADIUS],
        radius=WINDOW_RADIUS - 2,
        fill=HEADER_BG,
    )
    draw.line(
        [(wx + 3, wy + HEADER_HEIGHT), (wx + ww - 3, wy + HEADER_HEIGHT)],
        fill=HEADER_BORDER,
        width=2,
    )


def draw_member_columns(
    img,
    draw,
    members_level_high,
    members_level_1,
    window_rect,
    members_top,
    members_bottom,
    font_l1,
    font_l2,
    emoji_font_l1,
    emoji_font_l2,
    high_cols,
    low_cols,
    total_cols,
    row_height,
):
    wx, _, ww, _ = window_rect
    content_left = wx + CONTENT_PAD_X
    content_right = wx + ww - CONTENT_PAD_X
    total_width = content_right - content_left
    col_width = (total_width - (COLUMN_GAP * (total_cols - 1))) / total_cols

    col_starts = [content_left + (i * (col_width + COLUMN_GAP)) for i in range(total_cols)]

    for separator_idx in range(1, total_cols):
        separator_x = col_starts[separator_idx] - (COLUMN_GAP / 2)
        draw.line(
            [(separator_x, members_top - 16), (separator_x, members_bottom)],
            fill=SEPARATOR_COLOR,
            width=2,
        )

    badge_height = max(18, int(row_height * BADGE_HEIGHT_RATIO))
    badges = load_badges(badge_height)

    def draw_list(member_list, start_col_index, num_cols, highlight=False):
        if not member_list or num_cols <= 0:
            return

        items_per_col = math.ceil(len(member_list) / num_cols)
        index = 0
        for local_col in range(num_cols):
            column = start_col_index + local_col
            col_x = col_starts[column]
            max_text_width_base = col_width - 4

            for row in range(items_per_col):
                if index >= len(member_list):
                    return

                member = member_list[index]
                slot_y = members_top + (row * row_height)
                badge = badges.get(member["badge_rank"])
                text_x = col_x

                if badge:
                    badge_y = slot_y + ((row_height - badge.height) / 2)
                    img.paste(badge, (int(col_x), int(badge_y)), badge)
                    text_x += badge.width + 10

                current_font = font_l2 if (highlight or member["level"] >= 2) else font_l1
                current_emoji_font = emoji_font_l2 if (highlight or member["level"] >= 2) else emoji_font_l1
                text_color = EMPHASIS_TEXT if (highlight or member["level"] >= 2) else PRIMARY_TEXT
                max_text_width = max(10, int(max_text_width_base - (text_x - col_x)))
                text_to_draw = fit_text_to_width(
                    draw,
                    member["name"].strip(),
                    current_font,
                    max_text_width,
                    measure_fn=lambda value: measure_mixed_text_width(draw, value, current_font, current_emoji_font),
                )

                _, text_h = text_size(draw, "Ag", current_font)
                text_y = slot_y + ((row_height - text_h) / 2) - TEXT_VERTICAL_NUDGE
                draw_mixed_text(
                    draw=draw,
                    x=text_x,
                    y=text_y,
                    text=text_to_draw,
                    text_font=current_font,
                    emoji_font=current_emoji_font,
                    text_color=text_color,
                )
                index += 1

    draw_list(members_level_high, start_col_index=0, num_cols=high_cols, highlight=True)
    draw_list(members_level_1, start_col_index=high_cols, num_cols=low_cols, highlight=False)

    return row_height


def main():
    members = load_members()
    if not members:
        print("No data found!")
        return

    members_level_high = [member for member in members if member["level"] >= 2]
    members_level_1 = [member for member in members if member["level"] == 1]
    members_level_high.sort(key=lambda m: (-m["badge_rank"], m["name"].lower()))
    members_level_1.sort(key=lambda m: (-m["badge_rank"], m["name"].lower()))

    window_rect = (
        WINDOW_MARGIN_X,
        WINDOW_MARGIN_Y,
        IMAGE_WIDTH - (2 * WINDOW_MARGIN_X),
        IMAGE_HEIGHT - (2 * WINDOW_MARGIN_Y),
    )
    wx, wy, ww, wh = window_rect

    img = Image.new("RGBA", (IMAGE_WIDTH, IMAGE_HEIGHT), color=CANVAS_BG)
    draw = ImageDraw.Draw(img)

    draw_panel_frame(img, draw, window_rect)

    title_font = load_font(TITLE_FONT_CANDIDATES, 42)
    subtitle_font = load_font(NAME_FONT_CANDIDATES, 20)
    title_text = "Community Supporters"
    subtitle_text = "Automatically generated from member lists"
    title_x = wx + CONTENT_PAD_X
    title_y = wy + 28
    draw.text((title_x, title_y), title_text, font=title_font, fill=TITLE_COLOR)
    _, title_height = text_size(draw, title_text, title_font)
    draw.text((title_x, title_y + title_height + 10), subtitle_text, font=subtitle_font, fill=SUBTITLE_COLOR)

    members_top = wy + HEADER_HEIGHT + 22
    members_bottom = wy + wh - CONTENT_PAD_Y
    members_height = max(140, members_bottom - members_top)
    members_width = ww - (2 * CONTENT_PAD_X)

    layout = choose_column_layout(
        high_count=len(members_level_high),
        low_count=len(members_level_1),
        usable_width=members_width,
        usable_height=members_height,
    )

    all_names = [member["name"].strip() for member in members if member["name"].strip()]
    estimated_badge_width = int(layout["row_height"] * BADGE_HEIGHT_RATIO)
    optimized_adepto_size = optimize_base_font_size(
        draw=draw,
        names=all_names,
        row_height=layout["row_height"],
        col_width=layout["col_width"],
        badge_width=estimated_badge_width,
    )
    optimized_mecenato_size = max(optimized_adepto_size + 2, int(optimized_adepto_size * 1.08))

    base_font_size = max(MIN_FONT_SIZE, optimized_adepto_size - ADEPTO_FONT_REDUCTION)
    font_size_l2 = max(base_font_size + 1, optimized_mecenato_size - MECENATO_FONT_REDUCTION)

    font_l1 = load_font(NAME_FONT_CANDIDATES, base_font_size)
    font_l2 = load_font(HIGHLIGHT_FONT_CANDIDATES, font_size_l2)
    emoji_font_l1 = load_emoji_font(base_font_size)
    emoji_font_l2 = load_emoji_font(font_size_l2)

    row_height = draw_member_columns(
        img=img,
        draw=draw,
        members_level_high=members_level_high,
        members_level_1=members_level_1,
        window_rect=window_rect,
        members_top=members_top,
        members_bottom=members_bottom,
        font_l1=font_l1,
        font_l2=font_l2,
        emoji_font_l1=emoji_font_l1,
        emoji_font_l2=emoji_font_l2,
        high_cols=layout["high_cols"],
        low_cols=layout["low_cols"],
        total_cols=layout["total_cols"],
        row_height=layout["row_height"],
    )

    output_img = img.convert("RGB")
    output_img.save(OUTPUT_IMAGE, quality=JPEG_QUALITY, optimize=True, progressive=True)

    print(
        "Layout rendered: "
        f"cols={layout['total_cols']} (high={layout['high_cols']}, low={layout['low_cols']}), "
        f"row_height={row_height:.1f}, base_font={base_font_size}, high_font={font_size_l2}"
    )
    print(f"Successfully generated {OUTPUT_IMAGE}")


if __name__ == "__main__":
    main()
