"""
train_continue.py
IEEE EcoLink Project - Phase 3: Ultra Fine-Tuning
Continues training from an existing waste_classifier.h5 to push past 90% accuracy.
"""

import os
import shutil
import tensorflow as tf
from pathlib import Path
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

WORK_DIR = Path("_train_tmp")
TRAIN_DIR = WORK_DIR / "train"
VAL_DIR = WORK_DIR / "val"
MODEL_DIR = Path("models")
MODEL_H5_PATH = MODEL_DIR / "waste_classifier.h5"

IMG_SIZE = (224, 224)
BATCH_SIZE = 32
CLASSES = ["Organic", "Plastic", "Other"]

def main():
    print("=" * 65)
    print("  EcoLink IEEE — Phase 3 Ultra Fine-Tuning")
    print("=" * 65)

    if not MODEL_H5_PATH.exists():
        print(f"[ERROR] Existing model not found at {MODEL_H5_PATH}")
        return
        
    if not TRAIN_DIR.exists():
        print("[ERROR] Working dataset missing. Please run `python train.py` first to generate it.")
        return

    print("[1/3] Initializing Generators...")
    # Slightly less aggressive augmentation for ultra fine-tuning
    train_gen = ImageDataGenerator(
        rotation_range=15,
        zoom_range=0.1,
        width_shift_range=0.1,
        height_shift_range=0.1,
        horizontal_flip=True,
    ).flow_from_directory(
        TRAIN_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE,
        class_mode='categorical', classes=CLASSES, shuffle=True
    )

    val_gen = ImageDataGenerator().flow_from_directory(
        VAL_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE,
        class_mode='categorical', classes=CLASSES, shuffle=False
    )

    print("\n[2/3] Loading existing model and unfreezing all layers...")
    model = tf.keras.models.load_model(MODEL_H5_PATH)
    
    # Unfreeze the ENTIRE model to squeeze out the last bit of accuracy
    model.trainable = True
    
    # Keep BatchNormalization layers frozen to prevent loss of learned statistics
    for layer in model.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    # Extremely low learning rate to carefully nudge the weights without breaking them
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-6),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=6,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=2,
            verbose=1
        )
    ]

    print("\n[3/3] PHASE 3: Ultra Fine-Tuning (up to 15 Epochs)...")
    history = model.fit(
        train_gen,
        epochs=15,
        validation_data=val_gen,
        callbacks=callbacks,
        verbose=1
    )

    model.save(MODEL_H5_PATH)
    final_val_acc = max(history.history.get('val_accuracy', [0]))
    
    print("\n" + "=" * 65)
    print("  PHASE 3 COMPLETE")
    print(f"  New Final Validation Accuracy : {final_val_acc * 100:.2f}%")
    print(f"  Model successfully updated at {MODEL_H5_PATH}")
    print("=" * 65)
    
    # Cleanup tmp
    shutil.rmtree(WORK_DIR, ignore_errors=True)

if __name__ == '__main__':
    main()
