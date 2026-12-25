"""Время суток: небо, дымка, солнце. Числа подобраны под свет, просчитанный в папке studio."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Light:
    haze: str  # цвет дымки, в которой тонет конец улицы
    sun: tuple[float, float, float]  # сила солнца по красному, зелёному и синему
    sky: tuple[float, float, float]  # рассеянный свет сверху
    ground: tuple[float, float, float]  # свет, отражённый от земли
    near: float = 46.0  # с какого расстояния начинается дымка, м
    far: float = 235.0

    def pack(self) -> dict:
        return {
            "haze": self.haze,
            "sun": self.sun,
            "sky": self.sky,
            "ground": self.ground,
            "near": self.near,
            "far": self.far,
        }


LIGHTS = {
    "day": Light(haze="#d9e3ea", sun=(5.6, 5.1, 4.4), sky=(1.45, 1.65, 1.95), ground=(0.85, 0.72, 0.62)),
    "dusk": Light(haze="#eebd98", sun=(5.0, 2.9, 1.5), sky=(0.95, 0.85, 1.05), ground=(0.7, 0.5, 0.42)),
    "night": Light(haze="#5b525e", sun=(0.5, 0.55, 0.8), sky=(0.85, 0.78, 0.95), ground=(0.9, 0.6, 0.36)),
}
