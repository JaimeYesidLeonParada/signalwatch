# Compila eval_model para el PC contra un modelo exportado de Edge Impulse (biblioteca C++).
# Uso (MSYS2 ucrt64):
#   mingw32-make -j8 MODEL_DIR=<carpeta del modelo exportado> BUILD_DIR=<carpeta de salida>
# MODEL_DIR debe tener edge-impulse-sdk/, model-parameters/ y tflite-model/.
# Fuentes y opciones tomadas del ejemplo standalone de Edge Impulse.

MODEL_DIR ?= ../../../smartwatch_project/components/ei_model
BUILD_DIR ?= build

SDK := $(MODEL_DIR)/edge-impulse-sdk
CXXSOURCES := $(wildcard $(MODEL_DIR)/tflite-model/*.cpp) \
	$(wildcard $(SDK)/dsp/kissfft/*.cpp) \
	$(wildcard $(SDK)/dsp/dct/*.cpp) \
	$(SDK)/dsp/memory.cpp \
	$(wildcard $(SDK)/porting/mingw32/*.cpp)
CCSOURCES := $(wildcard $(SDK)/tensorflow/lite/kernels/*.cc) \
	$(wildcard $(SDK)/tensorflow/lite/kernels/internal/*.cc) \
	$(wildcard $(SDK)/tensorflow/lite/micro/kernels/*.cc) \
	$(wildcard $(SDK)/tensorflow/lite/micro/*.cc) \
	$(wildcard $(SDK)/tensorflow/lite/micro/memory_planner/*.cc) \
	$(wildcard $(SDK)/tensorflow/lite/core/api/*.cc)
CSOURCES := $(SDK)/tensorflow/lite/c/common.c

FLAGS := -I$(MODEL_DIR) -I$(MODEL_DIR)/model-parameters -I$(MODEL_DIR)/tflite-model -I$(SDK)/third_party \
	-DTF_LITE_DISABLE_X86_NEON=1 -DEI_CLASSIFIER_ENABLE_DETECTION_POSTPROCESS_OP=1 \
	-Os -DNDEBUG -w
CXXFLAGS := $(FLAGS) -std=c++17
CFLAGS := $(FLAGS)

# Cada objeto va a BUILD_DIR con su ruta aplanada para no chocar nombres.
obj = $(BUILD_DIR)/obj/$(subst /,_,$(subst ../,,$(1))).o
OBJS := $(foreach s,$(CXXSOURCES) $(CCSOURCES) $(CSOURCES),$(call obj,$(s))) $(BUILD_DIR)/obj/main.o

$(BUILD_DIR)/eval_model.exe: $(OBJS)
	g++ -o $@ $^ -lm

$(BUILD_DIR)/obj/main.o: main.cpp
	@mkdir -p $(dir $@)
	g++ $(CXXFLAGS) -c $< -o $@

# sim_alerts: logica de alertas del firmware sobre la salida de eval_model (no depende del modelo).
#   mingw32-make sim_alerts BUILD_DIR=<carpeta de salida>
FIRMWARE_MAIN ?= ../../../smartwatch_project/main
.PHONY: sim_alerts
sim_alerts: $(BUILD_DIR)/sim_alerts.exe
$(BUILD_DIR)/sim_alerts.exe: sim_alerts.c $(FIRMWARE_MAIN)/alert_module.c $(FIRMWARE_MAIN)/alert_module.h $(FIRMWARE_MAIN)/alert_catalog.c $(FIRMWARE_MAIN)/alert_catalog.h
	@mkdir -p $(dir $@)
	gcc -O2 -Wall -I$(FIRMWARE_MAIN) -o $@ sim_alerts.c $(FIRMWARE_MAIN)/alert_module.c $(FIRMWARE_MAIN)/alert_catalog.c

define rule
$(call obj,$(1)): $(1)
	@mkdir -p $$(dir $$@)
	$(2) -c $$< -o $$@
endef
$(foreach s,$(CXXSOURCES),$(eval $(call rule,$(s),g++ $(CXXFLAGS))))
$(foreach s,$(CCSOURCES),$(eval $(call rule,$(s),g++ $(CXXFLAGS))))
$(foreach s,$(CSOURCES),$(eval $(call rule,$(s),gcc $(CFLAGS))))
