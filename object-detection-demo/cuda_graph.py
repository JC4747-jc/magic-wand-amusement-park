import torch


class GraphInference:
    """Replay only the fixed-shape forward pass. Keep the original YOLO pre/postprocessing."""

    @torch.inference_mode()
    def __init__(self, predictor, example):
        # The PICF server has one serial worker per model. Ultralytics holds
        # its predictor lock across pre-processing, inference and post-processing.
        self.eager = predictor.inference
        self.replays = 0
        self.disabled = False
        self.input = predictor.preprocess([example])
        if not self.input.is_cuda:
            raise ValueError("CUDA graph requires a CUDA predictor")
        with torch.cuda.device(self.input.device):
            stream = torch.cuda.Stream()
            stream.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(stream):
                for _ in range(3):
                    self.eager(self.input)
            stream.synchronize()
            self.graph = torch.cuda.CUDAGraph()
            with torch.cuda.graph(self.graph, stream=stream):
                self.outputs = self.eager(self.input)
            self.graph.replay()
            torch.cuda.synchronize()

    def __call__(self, image, *args, **kwargs):
        if (self.disabled or args or kwargs or image.shape != self.input.shape or
                image.device != self.input.device or image.dtype != self.input.dtype):
            return self.eager(image, *args, **kwargs)
        try:
            self.input.copy_(image)
            self.graph.replay()
            self.replays += 1
            return self.outputs
        except RuntimeError as exc:
            self.disabled = True
            print(f"[Python] CUDA graph replay failed, falling back to eager inference: {exc}")
            return self.eager(image, *args, **kwargs)
