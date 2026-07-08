import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
from PIL import Image, ImageTk


class HighlightDetector:
    def __init__(self, image):
        self.image = image
        self.result_image = None

    def __preprocess(self):
        filtered = cv2.medianBlur(self.image, 5)
        gray = cv2.cvtColor(filtered, cv2.COLOR_BGR2GRAY)
        return gray

    def find_brightest_point(self, blur_radius):
        gray = self.__preprocess()
        blurred = cv2.GaussianBlur(gray, (blur_radius, blur_radius), 0)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(blurred)
        return max_loc, max_val

    def mark_highlight(self, blur_radius):
        point, brightness = self.find_brightest_point(blur_radius)
        result = self.image.copy()

        cv2.drawMarker(
            result,
            point,
            (0, 0, 255),
            markerType=cv2.MARKER_TILTED_CROSS,
            markerSize=30,
            thickness=2
        )

        self.result_image = result
        return result, point, brightness

    def save_result(self, filename):
        if self.result_image is not None:
            cv2.imwrite(filename, self.result_image)


class HighlightApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Фильтр Гаусса + Детекция бликов")
        self.root.geometry("1000x700")

        self.image = None
        self.detector = None

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        self.tab_control = ttk.Frame(self.notebook)
        self.tab_result = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_control, text="Управление")
        self.notebook.add(self.tab_result, text="Результат")

        self.blur_value = tk.IntVar(value=5)

        ttk.Label(self.tab_control, text="Выберите радиус размытия:").pack(pady=10)

        self.scale_blur = tk.Scale(
            self.tab_control,
            from_=1,
            to=21,
            resolution=2,
            orient="horizontal",
            variable=self.blur_value
        )
        self.scale_blur.pack(pady=10)

        self.button_load = ttk.Button(
            self.tab_control,
            text="Загрузить изображение",
            command=self.load_image
        )
        self.button_load.pack(pady=10)

        self.button_find = ttk.Button(
            self.tab_control,
            text="Найти блики",
            command=self.process_image
        )
        self.button_find.pack(pady=10)

        self.button_save = ttk.Button(
            self.tab_control,
            text="Сохранить результат",
            command=self.save_image
        )
        self.button_save.pack(pady=10)

        self.info_label = ttk.Label(self.tab_control, text="Изображение не загружено")
        self.info_label.pack(pady=10)

        self.image_label = ttk.Label(self.tab_result)
        self.image_label.pack(pady=20)

    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
        )

        if file_path:
            self.image = cv2.imread(file_path)
            if self.image is None:
                messagebox.showerror("Ошибка", "Не удалось загрузить изображение")
                return

            self.detector = HighlightDetector(self.image)
            self.info_label.config(text="Изображение успешно загружено")

    def process_image(self):
        if self.detector is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        result, point, brightness = self.detector.mark_highlight(self.blur_value.get())
        self.info_label.config(
            text=f"Самая яркая точка: {point}, яркость: {brightness:.2f}"
        )
        self.show_image(result)
        self.notebook.select(self.tab_result)

    def show_image(self, image):
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb)

        width, height = pil_image.size
        max_w, max_h = 800, 500
        scale = min(max_w / width, max_h / height, 1)

        new_size = (int(width * scale), int(height * scale))
        pil_image = pil_image.resize(new_size)

        tk_image = ImageTk.PhotoImage(pil_image)
        self.image_label.config(image=tk_image)
        self.image_label.image = tk_image

    def save_image(self):
        if self.detector is None or self.detector.result_image is None:
            messagebox.showwarning("Предупреждение", "Нет результата для сохранения")
            return

        file_path = filedialog.asksaveasfilename(
            title="Сохранить результат",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")]
        )

        if file_path:
            self.detector.save_result(file_path)
            messagebox.showinfo("Сохранение", "Результат успешно сохранён")


root = tk.Tk()
app = HighlightApp(root)
root.mainloop()