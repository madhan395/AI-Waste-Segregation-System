"""
train.py
IEEE EcoLink Project - Advanced Two-Phase Fine-Tuning with MobileNetV2.

Dataset Layout (Kaggle):
    dataset/
        cardboard/
        glass/
        metal/
        paper/
        plastic/
        trash/

Maps to 3 BIEC categories:
    Organic  <- trash
    Plastic  <- plastic, cardboard, paper
    Other    <- glass, metal
"""

import os
import shutil
import numpy as np
import tensorflow as tf
from pathlib import Path
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# ============================================================
# CONFIGURATION
# ============================================================
DATASET_ROOT = Path(r"X:\SRMIST\PROCOLLEGE FILES\College_\PROJECT_SESSION_\dataset")
WORK_DIR = Path("_train_tmp")
TRAIN_DIR = WORK_DIR / "train"
VAL_DIR = WORK_DIR / "val"

MODEL_DIR = Path("models")
MODEL_H5_PATH = MODEL_DIR / "waste_classifier.h5"

IMG_SIZE = (224, 224)
BATCH_SIZE = 32
VALIDATION_SPLIT = 0.20

LABEL_MAP = {
    "trash":     "Organic",
    "plastic":   "Plastic",
    "cardboard": "Plastic",
    "paper":     "Plastic",
    "glass":     "Other",
    "metal":     "Other",
}
CLASSES = ["Organic", "Plastic", "Other"]


# ============================================================
# HELPER: reorganise dataset
# ============================================================
def prepare_working_dataset():
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)

    for split in ["train", "val"]:
        for cls in CLASSES:
            (WORK_DIR / split / cls).mkdir(parents=True, exist_ok=True)

    counts = {cls: 0 for cls in CLASSES}

    for raw_label, biec_label in LABEL_MAP.items():
        src_dir = DATASET_ROOT / raw_label
        if not src_dir.exists():
            print(f"  [WARN] Not found: {src_dir}")
            continue

        files = list(src_dir.glob("*.*"))
        np.random.shuffle(files)
        split_idx = int(len(files) * (1 - VALIDATION_SPLIT))

        for i, fpath in enumerate(files):
            dest_split = "train" if i < split_idx else "val"
            dest = WORK_DIR / dest_split / biec_label / f"{raw_label}_{fpath.name}"
            shutil.copy2(fpath, dest)
            counts[biec_label] += 1

    print("  Class distribution in working dataset:")
    for cls, n in counts.items():
        print(f"    {cls}: {n} images")


# ============================================================
# MAIN
# ============================================================
def main():
    print("=" * 65)
    print("  EcoLink IEEE — Advanced Two-Phase Fine-Tuning")
    print("=" * 65)

    if not DATASET_ROOT.exists():
        print(f"[ERROR] Dataset not found at {DATASET_ROOT}")
        return

    MODEL_DIR.mkdir(exist_ok=True)

    print("[1/5] Preparing working dataset...")
    prepare_working_dataset()

    print("\n[2/5] Initializing Advanced Data Augmentation...")
    train_gen = ImageDataGenerator(
        rotation_range=30,
        zoom_range=0.2,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.15,
        horizontal_flip=True
    ).flow_from_directory(
        TRAIN_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        classes=CLASSES,
        shuffle=True
    )

    val_gen = ImageDataGenerator().flow_from_directory(
        VAL_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        classes=CLASSES,
        shuffle=False
    )

    print("\n[3/5] Building Model Architecture...")
    base_model = MobileNetV2(
        input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3),
        include_top=False,
        weights="imagenet"
    )
    
    # Phase 1: Freeze base model
    base_model.trainable = False

    inputs = tf.keras.Input(shape=(IMG_SIZE[0], IMG_SIZE[1], 3))
    x = preprocess_input(inputs)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(128, activation='relu')(x)
    outputs = tf.keras.layers.Dense(len(CLASSES), activation="softmax")(x)
    
    model = tf.keras.Model(inputs, outputs)

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )

    print("\n[4/5] PHASE 1: Warm-up Training (5 Epochs)...")
    model.fit(
        train_gen,
        epochs=5,
        validation_data=val_gen,
        verbose=1
    )

    print("\n[5/5] PHASE 2: Fine-Tuning (20 Epochs)...")
    # Unfreeze the top 30 layers of the base model
    base_model.trainable = True
    for layer in base_model.layers[:-30]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=5,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            verbose=1
        )
    ]

    history = model.fit(
        train_gen,
        epochs=20,
        validation_data=val_gen,
        callbacks=callbacks,
        verbose=1
    )

    model.save(MODEL_H5_PATH)
    
    final_val_acc = max(history.history.get('val_accuracy', [0]))
    
    print("\n" + "=" * 65)
    print("  TRAINING COMPLETE")
    print(f"  Final Validation Accuracy : {final_val_acc * 100:.2f}%")
    print(f"  Model successfully saved to {MODEL_H5_PATH}")
    print("=" * 65)

    # Cleanup tmp
    shutil.rmtree(WORK_DIR, ignore_errors=True)

if __name__ == '__main__':
    main()
