# Potato Doctor — Viva Questions and Answers

## Project overview

**1. What is your project?**  
Potato Doctor is an image-based student project. It checks whether an uploaded image appears to contain a potato leaf and classifies a potato-leaf image as Early Blight, Late Blight, or Healthy. It also displays a rule-based segmentation overlay and an estimated damaged-area percentage.

**2. What already existed?**  
The PlantVillage dataset and earlier research on plant-disease classification already existed. Mohanty et al. (2016) is an example of earlier deep-learning work in this area. My project uses a Random Forest baseline based on colour and texture features, with additional processing and application functionality.

**3. What did you implement?**  
I implemented the image-classification pipeline, a potato/non-potato gate, training-set augmentation and balancing, a robustness comparison, a rule-based segmentation display, estimated damage percentage, and a Streamlit interface that provides a result and advice.

**4. Are these completely new ideas?**  
No. These are established techniques combined in a student project. The project contribution is implementing and integrating them into this application.

## Machine learning

**5. What is a feature?**  
A feature is a measurable value extracted from an image, such as a colour or texture measurement, that the model uses to make a prediction.

**6. What is a Random Forest?**  
A Random Forest is an ensemble of decision trees. The trees make predictions and their votes are combined to produce the final class.

**7. Why split the dataset into training and testing sets?**  
The training set is used to fit the model. The held-out test set is used to evaluate it on original images that were not used for fitting.

**8. What split did you use?**  
The training script uses an 80% training and 20% testing split of the original images.

**9. What is data augmentation?**  
Data augmentation creates altered versions of training images, for example by rotating, changing brightness, or applying blur. It can help the model handle image variation, but augmented copies are not new independent photographs.

**10. How did you balance the classes?**  
The script splits the original images first and then augments training images until the training classes have equal counts. The Healthy training subset has approximately 121 original images and uses augmented copies to reach 800 training examples. The test set remains based on original images.

**11. Why not augment before splitting?**  
If an original image and a transformed copy were placed in different sets, the test set could contain a near-duplicate of an image seen during training. That can make evaluation overly optimistic. Splitting first helps avoid this form of leakage.

## Evaluation results

**12. What does your confusion matrix show?**  
It shows the actual class against the model's predicted class for 431 held-out images across Early Blight, Healthy, and Late Blight.

**13. What was the confusion-matrix accuracy?**  
The matrix shows 424 correct predictions out of 431 images. The accuracy is `424 / 431 × 100 = 98.38%`.

**14. How many images from each class were correctly classified?**  
Early Blight: 198 out of 200. Healthy: 31 out of 31. Late Blight: 195 out of 200.

**15. What are the class recalls shown by the matrix?**  
Early Blight recall is 99.00%, Healthy recall is 100.00%, and Late Blight recall is 97.50%. Recall is the proportion of actual examples of a class that were correctly identified.

**16. Does the 100% Healthy recall prove the model is perfect on healthy leaves?**  
No. The Healthy test subset contains only 31 images. The result is encouraging for this test set, but more genuine Healthy images are needed to evaluate broader performance.

**17. What does `results.csv` report for the Robust (Final) model?**  
It reports 98.4% for Normal, 96.1% for Dim, 96.3% for Blurry, and 100.0% for Healthy found. These are the script's condition-specific outputs and are separate from the 431-image confusion-matrix accuracy.

**18. Is the confusion matrix an evaluation of the Not-potato gate?**  
No. The shown confusion matrix contains only the three potato disease classes. The Not-potato gate is a separate stage and needs its own clearly documented evaluation.

**19. Did you test the web application?**  
Yes. I manually tested one example each for Early Blight, Late Blight, Healthy potato leaf, and a tomato/non-potato leaf. These are functional smoke tests, not a large-scale accuracy evaluation.

## Image processing and segmentation

**20. What is image segmentation?**  
Image segmentation divides an image into regions. In this project, the processing estimates the background, leaf area, and suspected diseased regions.

**21. How do you estimate the leaf area?**  
The segmentation code uses colour-based rules and thresholding, including the Otsu method, to estimate a leaf mask. The result can be affected by lighting, background and leaf appearance.

**22. How do you estimate suspected diseased regions?**  
The code looks for grey or brown regions inside the estimated leaf mask using image-processing rules.

**23. How is the damage percentage calculated?**  
It is calculated as:

`(suspected diseased pixels inside the leaf / detected leaf pixels) × 100`

**24. Is this a trained segmentation model?**  
No. It is rule-based image processing, not a learned semantic-segmentation model.

**25. Is the damage percentage a scientifically validated measurement?**  
No. It is a heuristic estimate. The overlay can mark healthy areas incorrectly or miss diseased areas, so the percentage should not be treated as a definitive agronomic measurement.

## Application behaviour

**26. What happens when a non-potato image is uploaded?**  
A separate gate checks whether the image appears to be a potato leaf. If it rejects the image, the application reports that it is not a potato leaf rather than running the disease classification as if it were a potato sample.

**27. What is a confidence score?**  
It is a model-generated score associated with a prediction. It is not a guarantee that the prediction is correct.

**28. What does the “Not sure” result mean?**  
The application can avoid giving a confident disease label when the model's highest vote share is below the configured confidence threshold.

**29. How are severity labels chosen?**  
The current project uses its own percentage thresholds: below 10% is Mild, below 25% is Moderate, and 25% or above is Severe. These are project-defined display thresholds, not validated agricultural standards.

## Limitations and future improvements

**30. What are the main limitations?**  
The Healthy class has fewer original images; augmentation does not add new real-world diversity; segmentation is rule-based; the gate and classifier may behave differently on field photographs; and the confusion matrix evaluates only the three disease classes.

**31. Why might field photographs be difficult?**  
The dataset may not represent the variety of lighting, backgrounds, camera quality, leaf ages, varieties and environments found in real fields. Performance can change when the input differs from the training data.

**32. How would you improve the project?**  
I would collect more diverse, genuine images—especially Healthy leaves and field photographs—check for duplicate images, evaluate the Not-potato gate separately, validate segmentation against manually labelled masks, and test on a separate field-image dataset.

**33. What should a farmer do with the result?**  
Treat it as an initial decision-support indication, not a final diagnosis. An agriculture specialist should confirm the condition before crop-treatment decisions are made.


## Camera capture and manual application checks

**34. Can a user take a photo directly in the application?**  
Yes. The Streamlit interface offers two input methods: upload an existing JPG/PNG image or use `st.camera_input()` to capture an image through a supported browser camera. Camera permission must be allowed, and browser security requirements may require localhost or HTTPS.

**35. How did you manually check the application?**  
I checked one sample each for Early Blight, Healthy, Late Blight, and a non-potato image. The observed outputs were Early Blight (99.1% confidence), Healthy (99.7%), Late Blight (91.1%), and Not a potato leaf. These are individual functional smoke tests, not a statistical evaluation. The damage percentage is a rule-based estimate and should not be treated as a validated agronomic measurement.
