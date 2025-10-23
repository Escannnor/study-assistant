import cv2
import numpy as np

class DiagramDetector:
    def __init__(self):
        self.edge_threshold = 0.1
        self.contour_threshold = 3
    
    def detect_diagrams(self, image_path):
        """Detect visual elements that might be diagrams"""
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return {"has_diagrams": False, "error": "Could not read image"}
            
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            results = {
                'has_diagrams': False,
                'edge_density': 0,
                'contour_count': 0,
                'shape_count': 0,
                'line_count': 0
            }
            
            # Edge detection analysis
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / (gray.size)
            results['edge_density'] = edge_density
            
            # Contour analysis
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            large_contours = [c for c in contours if cv2.contourArea(c) > 100]
            results['contour_count'] = len(large_contours)
            
            # Shape detection
            shapes = self.detect_shapes(large_contours)
            results['shape_count'] = len(shapes)
            
            # Line detection
            lines = self.detect_lines(edges)
            results['line_count'] = len(lines)
            
            # Determine if this is likely a diagram
            is_diagram = (edge_density > self.edge_threshold or 
                         len(large_contours) > self.contour_threshold or
                         len(shapes) > 2 or
                         len(lines) > 5)
            
            results['has_diagrams'] = is_diagram
            results['shapes'] = shapes
            
            return results
            
        except Exception as e:
            return {"has_diagrams": False, "error": str(e)}
    
    def detect_shapes(self, contours):
        """Detect basic shapes in contours"""
        shapes = []
        for contour in contours:
            if cv2.contourArea(contour) < 100:
                continue
                
            perimeter = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.04 * perimeter, True)
            
            shape_name = "unknown"
            if len(approx) == 3:
                shape_name = "triangle"
            elif len(approx) == 4:
                x, y, w, h = cv2.boundingRect(approx)
                aspect_ratio = w / float(h)
                shape_name = "square" if 0.95 <= aspect_ratio <= 1.05 else "rectangle"
            elif len(approx) == 5:
                shape_name = "pentagon"
            elif len(approx) >= 6:
                shape_name = "circle"
            
            shapes.append(shape_name)
        
        return shapes
    
    def detect_lines(self, edges):
        """Detect straight lines using Hough Transform"""
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=50, minLineLength=50, maxLineGap=10)
        return lines if lines is not None else []