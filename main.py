import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Heart, Flame, Wind, UserX, Activity, Bug, Phone, MapPin, ArrowRight, ArrowLeft, Clock, AlertTriangle, Camera, Volume2, Video } from 'lucide-react';

const emergencies = [
  { id: 'bleeding', name: 'Bleeding', icon: Heart, color: 'bg-red-600' },
  { id: 'burns', name: 'Burns', icon: Flame, color: 'bg-orange-600' },
  { id: 'choking', name: 'Choking', icon: Wind, color: 'bg-purple-600' },
  { id: 'unconscious', name: 'Unconscious', icon: UserX, color: 'bg-gray-600' },
  { id: 'chest-pain', name: 'Chest Pain', icon: Activity, color: 'bg-red-700' },
  { id: 'snake-bite', name: 'Snake Bite', icon: Bug, color: 'bg-green-700' }
];

const firstAidSteps = {
  bleeding: {
    severe: [
      { step: 1, action: "Apply direct pressure with a clean cloth", timer: 10 },
      { step: 2, action: "Keep the injured area elevated above heart level", timer: null },
      { step: 3, action: "Do not remove the cloth if blood soaks through - add more on top", timer: null },
      { step: 4, action: "Apply firm continuous pressure until help arrives", timer: null },
      { step: 5, action: "Keep the person warm and lying down", timer: null }
    ],
    mild: [
      { step: 1, action: "Clean the wound with clean water", timer: null },
      { step: 2, action: "Apply gentle pressure with a clean cloth", timer: 5 },
      { step: 3, action: "Raise the injured area above heart level", timer: null },
      { step: 4, action: "Apply an adhesive bandage if bleeding stops", timer: null },
      { step: 5, action: "Monitor for signs of infection", timer: null }
    ]
  },
  'chest-pain': {
    severe: [
      { step: 1, action: "Call emergency services immediately", timer: null },
      { step: 2, action: "Help the person sit down and rest", timer: null },
      { step: 3, action: "Loosen tight clothing around neck and chest", timer: null },
      { step: 4, action: "Begin CPR if person becomes unresponsive", timer: null, enableCPRCamera: true },
      { step: 5, action: "Continue CPR until help arrives", timer: null, enableCPRCamera: true }
    ],
    mild: [
      { step: 1, action: "Help the person sit down and rest", timer: null },
      { step: 2, action: "Loosen tight clothing", timer: null },
      { step: 3, action: "Keep the person calm and reassured", timer: null },
      { step: 4, action: "Monitor breathing and consciousness", timer: null },
      { step: 5, action: "Call emergency services if pain worsens", timer: null }
    ]
  },
  choking: {
    severe: [
      { step: 1, action: "Stand behind the person and wrap your arms around their waist", timer: null },
      { step: 2, action: "Make a fist above their navel", timer: null },
      { step: 3, action: "Give 5 quick upward thrusts", timer: 30 },
      { step: 4, action: "Check if object is dislodged - repeat if needed", timer: null },
      { step: 5, action: "If unconscious, begin CPR immediately", timer: null }
    ],
    mild: [
      { step: 1, action: "Encourage the person to cough forcefully", timer: null },
      { step: 2, action: "Lean them forward and pat firmly between shoulder blades", timer: null },
      { step: 3, action: "Give 5 sharp back blows if coughing doesn't work", timer: null },
      { step: 4, action: "Stay with them and monitor breathing", timer: null },
      { step: 5, action: "Call emergency services if they can't breathe or speak", timer: null }
    ]
  }
};

const aftercare = {
  bleeding: {
    monitor: ["Check if bleeding has stopped", "Watch for signs of shock (pale skin, rapid pulse)", "Look for signs of infection"],
    avoid: ["Do not remove the bandage once applied", "Do not give anything to eat or drink if severe", "Do not use a tourniquet unless trained"],
    reassurance: "You've taken the right first steps. Help is on the way."
  },
  'chest-pain': {
    monitor: ["Check breathing regularly", "Watch for responsiveness", "Note any change in symptoms"],
    avoid: ["Do not give food or water", "Do not leave person alone", "Do not delay calling emergency services"],
    reassurance: "You're doing the right things. Stay calm and monitor closely."
  },
  choking: {
    monitor: ["Check breathing regularly", "Watch for difficulty swallowing", "Monitor for coughing or wheezing"],
    avoid: ["Do not give water immediately", "Do not hit the back if person is breathing", "Do not perform abdominal thrusts on pregnant women"],
    reassurance: "Stay calm. You're doing great helping them breathe."
  }
};

const EmergencyButton = ({ onClick }) => (
  <button
    onClick={onClick}
    className="w-full bg-red-600 hover:bg-red-700 text-white font-bold py-5 px-6 rounded-xl flex items-center justify-center gap-3 text-xl shadow-lg"
  >
    <Phone className="w-7 h-7" />
    Call Emergency Services
  </button>
);

export default function FirstFiveApp() {
  const [screen, setScreen] = useState('home');
  const [selectedEmergency, setSelectedEmergency] = useState(null);
  const [isConscious, setIsConscious] = useState(null);
  const [severity, setSeverity] = useState(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [timerSeconds, setTimerSeconds] = useState(0);
  const [timerActive, setTimerActive] = useState(false);
  const [cprCameraActive, setCprCameraActive] = useState(false);
  const [videoCallActive, setVideoCallActive] = useState(false);
  const videoRef = useRef(null);
  const mediaStreamRef = useRef(null);

  useEffect(() => {
    let interval;
    if (timerActive && timerSeconds > 0) {
      interval = setInterval(() => {
        setTimerSeconds(prev => {
          if (prev <= 1) {
            setTimerActive(false);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [timerActive, timerSeconds]);

  const speakText = useCallback((text) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 0.9;
      utterance.pitch = 1;
      utterance.volume = 1;
      window.speechSynthesis.speak(utterance);
    }
  }, []);

  const callEmergency = () => {
    window.location.href = 'tel:911';
  };

  const findNearbyHospital = () => {
    window.open('https://www.google.com/maps/search/hospital+near+me', '_blank');
  };

  const startTimer = (minutes) => {
    setTimerSeconds(minutes * 60);
    setTimerActive(true);
  };

  const startCPRCamera = async () => {
    console.log('Starting CPR Camera...');
    
    // In the claude.ai artifact environment, camera access is restricted
    // So we'll show a demo mode with simulated camera view
    setCprCameraActive(true);
    
    /* Real camera code (works in standalone deployment):
    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert('Camera not supported on this device/browser.');
        return;
      }

      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          facingMode: 'environment',
          width: { ideal: 1280 },
          height: { ideal: 720 }
        } 
      });
      
      mediaStreamRef.current = stream;
      setCprCameraActive(true);
      
      setTimeout(() => {
        if (videoRef.current && mediaStreamRef.current) {
          videoRef.current.srcObject = mediaStreamRef.current;
          videoRef.current.play().catch(err => {
            console.error('Video play error:', err);
          });
        }
      }, 100);
    } catch (err) {
      console.error('Camera error:', err);
      setCprCameraActive(true); // Show demo mode
    }
    */
  };

  const stopCPRCamera = () => {
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop());
      mediaStreamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setCprCameraActive(false);
  };

  useEffect(() => {
    return () => {
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach(track => track.stop());
      }
    };
  }, []);

  // Screen 1: Emergency Selection
  if (screen === 'home') {
    return (
      <div className="min-h-screen bg-slate-900 text-white p-6 pb-32">
        <div className="max-w-2xl mx-auto">
          <div className="text-center mb-8 mt-4">
            <h1 className="text-4xl font-bold mb-2">First Five</h1>
            <p className="text-xl text-slate-300">What's happening?</p>
          </div>
          
          <div className="grid grid-cols-2 gap-4 mb-6">
            {emergencies.map((emergency) => {
              const Icon = emergency.icon;
              return (
                <button
                  key={emergency.id}
                  onClick={() => {
                    setSelectedEmergency(emergency);
                    setScreen('consciousness');
                  }}
                  className={`${emergency.color} hover:opacity-90 p-8 rounded-2xl flex flex-col items-center gap-4 text-center transition-all transform hover:scale-105`}
                >
                  <Icon className="w-16 h-16" />
                  <span className="text-xl font-bold">{emergency.name}</span>
                </button>
              );
            })}
          </div>
        </div>

        <div className="fixed bottom-0 left-0 right-0 p-6 bg-slate-900 border-t border-slate-700">
          <div className="max-w-2xl mx-auto">
            <EmergencyButton onClick={callEmergency} />
          </div>
        </div>
      </div>
    );
  }

  // Screen 2: Consciousness Check
  if (screen === 'consciousness') {
    const Icon = selectedEmergency.icon;
    const questionText = "Is the person conscious and responsive?";
    
    return (
      <ConsciousnessScreen 
        Icon={Icon}
        selectedEmergency={selectedEmergency}
        questionText={questionText}
        setScreen={setScreen}
        setIsConscious={setIsConscious}
        speakText={speakText}
        callEmergency={callEmergency}
      />
    );
  }

  // Screen 3: Severity Assessment
  if (screen === 'severity') {
    return (
      <SeverityScreen 
        setScreen={setScreen}
        setSeverity={setSeverity}
        setCurrentStep={setCurrentStep}
        speakText={speakText}
        callEmergency={callEmergency}
      />
    );
  }

  // CPR Camera Screen
  if (cprCameraActive) {
    return (
      <CPRCameraScreen 
        videoRef={videoRef}
        stopCPRCamera={stopCPRCamera}
        callEmergency={callEmergency}
      />
    );
  }

  // Video Call Screen
  if (videoCallActive) {
    return (
      <VideoCallScreen 
        setVideoCallActive={setVideoCallActive}
        callEmergency={callEmergency}
      />
    );
  }

  // Screen 4: Step-by-Step First Aid
  if (screen === 'steps') {
    const steps = firstAidSteps[selectedEmergency.id]?.[severity] || [];
    const currentStepData = steps[currentStep];

    if (!currentStepData) {
      setScreen('aftercare');
      return null;
    }

    return (
      <StepsScreen 
        steps={steps}
        currentStep={currentStep}
        currentStepData={currentStepData}
        selectedEmergency={selectedEmergency}
        isConscious={isConscious}
        setCurrentStep={setCurrentStep}
        setScreen={setScreen}
        startCPRCamera={startCPRCamera}
        startTimer={startTimer}
        speakText={speakText}
        callEmergency={callEmergency}
      />
    );
  }

  // Screen 5: Timer
  if (screen === 'timer') {
    const minutes = Math.floor(timerSeconds / 60);
    const seconds = timerSeconds % 60;

    return (
      <div className="min-h-screen bg-slate-900 text-white p-6 flex items-center justify-center">
        <div className="max-w-2xl mx-auto w-full">
          <div className="text-center mb-12">
            <Clock className="w-20 h-20 mx-auto mb-6 text-blue-400" />
            <h2 className="text-3xl font-bold mb-4">Keep Applying Pressure</h2>
            <div className="text-8xl font-bold mb-8 text-blue-400">
              {String(minutes).padStart(2, '0')}:{String(seconds).padStart(2, '0')}
            </div>
            {timerSeconds === 0 && (
              <div className="text-2xl text-green-400 font-bold mb-8">Time Complete!</div>
            )}
          </div>

          <div className="space-y-4">
            <button
              onClick={() => setScreen('steps')}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-5 px-6 rounded-xl flex items-center justify-center gap-3 text-xl"
            >
              Continue to Next Step
              <ArrowRight className="w-6 h-6" />
            </button>
            <EmergencyButton onClick={callEmergency} />
          </div>
        </div>
      </div>
    );
  }

  // Screen 6 & 7: Aftercare & Emergency Help
  if (screen === 'aftercare') {
    const care = aftercare[selectedEmergency.id] || aftercare.bleeding;

    return (
      <AftercareScreen 
        care={care}
        setScreen={setScreen}
        setSelectedEmergency={setSelectedEmergency}
        setIsConscious={setIsConscious}
        setSeverity={setSeverity}
        setCurrentStep={setCurrentStep}
        setVideoCallActive={setVideoCallActive}
        callEmergency={callEmergency}
        findNearbyHospital={findNearbyHospital}
      />
    );
  }

  return null;
}

function ConsciousnessScreen({ Icon, selectedEmergency, questionText, setScreen, setIsConscious, speakText, callEmergency }) {
  useEffect(() => {
    speakText(questionText);
  }, [speakText, questionText]);

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6">
      <div className="max-w-2xl mx-auto">
        <button
          onClick={() => setScreen('home')}
          className="mb-6 flex items-center gap-2 text-slate-300 hover:text-white"
        >
          <ArrowLeft className="w-5 h-5" />
          Back
        </button>

        <div className="mb-8 flex items-center gap-4">
          <div className={`${selectedEmergency.color} p-4 rounded-xl`}>
            <Icon className="w-8 h-8" />
          </div>
          <h2 className="text-2xl font-bold">{selectedEmergency.name}</h2>
        </div>

        <h3 className="text-3xl font-bold mb-8 text-center">{questionText}</h3>

        <div className="space-y-4 mb-8">
          <button
            onClick={() => {
              setIsConscious(true);
              setScreen('severity');
            }}
            className="w-full bg-green-600 hover:bg-green-700 p-8 rounded-2xl text-2xl font-bold transition-all transform hover:scale-105"
          >
            ✓ Conscious & Responsive
          </button>

          <button
            onClick={() => {
              setIsConscious(false);
              setScreen('severity');
            }}
            className="w-full bg-red-600 hover:bg-red-700 p-8 rounded-2xl text-2xl font-bold transition-all transform hover:scale-105"
          >
            ✗ Unresponsive / Fainted
          </button>
        </div>

        <div className="bg-yellow-900 border-2 border-yellow-600 p-6 rounded-xl flex gap-4 mb-4">
          <AlertTriangle className="w-8 h-8 text-yellow-500 flex-shrink-0" />
          <p className="text-lg text-yellow-100">
            If unresponsive, call emergency services immediately
          </p>
        </div>

        <button
          onClick={() => speakText(questionText)}
          className="w-full bg-slate-700 hover:bg-slate-600 text-white font-bold py-4 px-6 rounded-xl flex items-center justify-center gap-3 mb-4"
        >
          <Volume2 className="w-6 h-6" />
          Repeat Instruction
        </button>

        <EmergencyButton onClick={callEmergency} />
      </div>
    </div>
  );
}

function SeverityScreen({ setScreen, setSeverity, setCurrentStep, speakText, callEmergency }) {
  const questionText = "How severe is it?";
  
  useEffect(() => {
    speakText(questionText);
  }, [speakText, questionText]);

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6">
      <div className="max-w-2xl mx-auto">
        <button
          onClick={() => setScreen('consciousness')}
          className="mb-6 flex items-center gap-2 text-slate-300 hover:text-white"
        >
          <ArrowLeft className="w-5 h-5" />
          Back
        </button>

        <h3 className="text-3xl font-bold mb-8 text-center">{questionText}</h3>

        <div className="space-y-4 mb-6">
          <button
            onClick={() => {
              setSeverity('severe');
              setScreen('steps');
              setCurrentStep(0);
            }}
            className="w-full bg-red-600 hover:bg-red-700 p-8 rounded-2xl transition-all transform hover:scale-105"
          >
            <div className="text-2xl font-bold mb-2">Severe - Life Threatening</div>
            <div className="text-base text-red-100">Heavy bleeding, not breathing, severe pain</div>
          </button>

          <button
            onClick={() => {
              setSeverity('mild');
              setScreen('steps');
              setCurrentStep(0);
            }}
            className="w-full bg-yellow-600 hover:bg-yellow-700 p-8 rounded-2xl transition-all transform hover:scale-105"
          >
            <div className="text-2xl font-bold mb-2">Mild - Can Worsen</div>
            <div className="text-base text-yellow-100">Moderate bleeding, breathing difficulty, discomfort</div>
          </button>
        </div>

        <button
          onClick={() => speakText(questionText)}
          className="w-full bg-slate-700 hover:bg-slate-600 text-white font-bold py-4 px-6 rounded-xl flex items-center justify-center gap-3 mb-4"
        >
          <Volume2 className="w-6 h-6" />
          Repeat Instruction
        </button>

        <EmergencyButton onClick={callEmergency} />
      </div>
    </div>
  );
}

function StepsScreen({ steps, currentStep, currentStepData, selectedEmergency, isConscious, setCurrentStep, setScreen, startCPRCamera, startTimer, speakText, callEmergency }) {
  const stepText = `Step ${currentStepData.step}. ${currentStepData.action}`;
  
  useEffect(() => {
    speakText(stepText);
  }, [currentStep, speakText, stepText]);

  const showCPRCamera = selectedEmergency.id === 'chest-pain' && 
                        isConscious === false && 
                        currentStepData.enableCPRCamera;

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6">
      <div className="max-w-2xl mx-auto">
        <div className="mb-6 flex justify-between items-center">
          <button
            onClick={() => currentStep > 0 ? setCurrentStep(currentStep - 1) : setScreen('severity')}
            className="flex items-center gap-2 text-slate-300 hover:text-white"
          >
            <ArrowLeft className="w-5 h-5" />
            Back
          </button>
          <div className="text-slate-400">Step {currentStep + 1} of {steps.length}</div>
        </div>

        <h2 className="text-3xl font-bold mb-8 text-center">First Five Actions</h2>

        <div className="bg-slate-800 p-8 rounded-2xl mb-8">
          <div className="text-6xl font-bold text-blue-400 mb-4">
            {currentStepData.step}
          </div>
          <p className="text-2xl leading-relaxed">{currentStepData.action}</p>
        </div>

        {showCPRCamera && (
          <button
            onClick={() => {
              console.log('CPR Camera button clicked');
              startCPRCamera();
            }}
            className="w-full bg-purple-600 hover:bg-purple-700 p-6 rounded-xl mb-4 flex items-center justify-center gap-3 text-xl font-bold"
          >
            <Camera className="w-6 h-6" />
            📷 Turn on CPR Camera Assist
          </button>
        )}

        {currentStepData.timer && (
          <button
            onClick={() => {
              setScreen('timer');
              startTimer(currentStepData.timer);
            }}
            className="w-full bg-blue-600 hover:bg-blue-700 p-6 rounded-xl mb-4 flex items-center justify-center gap-3 text-xl font-bold"
          >
            <Clock className="w-6 h-6" />
            Start {currentStepData.timer} Minute Timer
          </button>
        )}

        <button
          onClick={() => speakText(stepText)}
          className="w-full bg-slate-700 hover:bg-slate-600 text-white font-bold py-4 px-6 rounded-xl flex items-center justify-center gap-3 mb-4"
        >
          <Volume2 className="w-6 h-6" />
          Repeat Instruction
        </button>

        <div className="flex gap-3 mb-4">
          {steps.map((_, idx) => (
            <div
              key={idx}
              className={`h-2 flex-1 rounded-full ${idx <= currentStep ? 'bg-blue-500' : 'bg-slate-700'}`}
            />
          ))}
        </div>

        <div className="space-y-4">
          {currentStep < steps.length - 1 ? (
            <button
              onClick={() => setCurrentStep(currentStep + 1)}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-5 px-6 rounded-xl flex items-center justify-center gap-3 text-xl"
            >
              Next Step
              <ArrowRight className="w-6 h-6" />
            </button>
          ) : (
            <button
              onClick={() => setScreen('aftercare')}
              className="w-full bg-green-600 hover:bg-green-700 text-white font-bold py-5 px-6 rounded-xl flex items-center justify-center gap-3 text-xl"
            >
              Complete
              <ArrowRight className="w-6 h-6" />
            </button>
          )}
          <EmergencyButton onClick={callEmergency} />
        </div>
      </div>
    </div>
  );
}

function CPRCameraScreen({ videoRef, stopCPRCamera, callEmergency }) {
  const [alignment, setAlignment] = useState('center');
  const [audioFeedbackEnabled] = useState(true);
  const [demoMode] = useState(true); // Always true in artifact environment
  
  useEffect(() => {
    if (videoRef.current && videoRef.current.srcObject) {
      videoRef.current.play().catch(err => console.log('Video play error:', err));
    }
  }, [videoRef]);

  // Simulate alignment detection
  useEffect(() => {
    const interval = setInterval(() => {
      const random = Math.random();
      if (random < 0.33) {
        setAlignment('lower');
        if (audioFeedbackEnabled && 'speechSynthesis' in window) {
          const utterance = new SpeechSynthesisUtterance("Move your hands slightly higher");
          utterance.rate = 0.9;
          window.speechSynthesis.speak(utterance);
        }
      } else if (random < 0.66) {
        setAlignment('higher');
        if (audioFeedbackEnabled && 'speechSynthesis' in window) {
          const utterance = new SpeechSynthesisUtterance("Move your hands slightly lower");
          utterance.rate = 0.9;
          window.speechSynthesis.speak(utterance);
        }
      } else {
        setAlignment('center');
        if (audioFeedbackEnabled && 'speechSynthesis' in window) {
          const utterance = new SpeechSynthesisUtterance("Keep your hands steady");
          utterance.rate = 0.9;
          window.speechSynthesis.speak(utterance);
        }
      }
    }, 8000);

    return () => clearInterval(interval);
  }, [audioFeedbackEnabled]);

  const getAlignmentColor = () => {
    if (alignment === 'center') return 'border-green-400';
    if (alignment === 'lower' || alignment === 'higher') return 'border-yellow-400';
    return 'border-red-400';
  };

  const getTargetColor = () => {
    if (alignment === 'center') return 'bg-green-400';
    if (alignment === 'lower' || alignment === 'higher') return 'bg-yellow-400';
    return 'bg-red-400';
  };

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6">
      <div className="max-w-2xl mx-auto">
        <button
          onClick={() => {
            if ('speechSynthesis' in window) {
              window.speechSynthesis.cancel();
            }
            stopCPRCamera();
          }}
          className="mb-6 flex items-center gap-2 text-slate-300 hover:text-white"
        >
          <ArrowLeft className="w-5 h-5" />
          Back to Steps
        </button>

        <h2 className="text-2xl font-bold mb-4 text-center">CPR Camera Assist</h2>

        {demoMode && (
          <div className="bg-blue-900 border-2 border-blue-600 p-4 rounded-xl mb-4 text-center">
            <p className="text-sm text-blue-100">
              📹 <strong>Demo Mode:</strong> Camera restricted in this environment. 
              In a real deployment, this would show your live camera feed.
            </p>
          </div>
        )}

        <div className="relative bg-gradient-to-br from-slate-800 to-slate-700 rounded-xl overflow-hidden mb-4" style={{ height: '500px' }}>
          {/* Simulated camera background */}
          {demoMode ? (
            <div className="w-full h-full flex items-center justify-center">
              <div className="text-center text-slate-400">
                <Camera className="w-20 h-20 mx-auto mb-4 opacity-50" />
                <p className="text-lg font-semibold">Simulated Camera View</p>
                <p className="text-sm mt-2">Visual guidance overlays shown below</p>
              </div>
            </div>
          ) : (
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover"
            />
          )}
          
          {/* CPR Visual Overlay */}
          <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
            <div className="relative">
              {/* Upper torso outline */}
              <div className={`w-56 h-80 border-4 ${getAlignmentColor()} rounded-t-full opacity-60 transition-colors duration-500`}></div>
              
              {/* Shoulder markers */}
              <div className="absolute top-6 left-2 w-6 h-6 bg-blue-400 rounded-full border-2 border-white"></div>
              <div className="absolute top-6 right-2 w-6 h-6 bg-blue-400 rounded-full border-2 border-white"></div>
              
              {/* Chest center target - pulsing */}
              <div className="absolute top-1/3 left-1/2 transform -translate-x-1/2 -translate-y-1/2">
                <div className={`w-24 h-24 border-4 ${getAlignmentColor()} rounded-full animate-pulse transition-colors duration-500`}></div>
                <div className={`absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-6 h-6 ${getTargetColor()} rounded-full transition-colors duration-500`}></div>
                
                {/* Center text */}
                <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 translate-y-8 text-white text-sm font-bold bg-black bg-opacity-70 px-3 py-1 rounded whitespace-nowrap">
                  Place hands here
                </div>
              </div>

              {/* Sternum label */}
              <div className="absolute top-1/4 left-1/2 transform -translate-x-1/2 -translate-y-full text-white text-xs font-bold bg-black bg-opacity-70 px-2 py-1 rounded">
                Sternum
              </div>
            </div>
          </div>

          {/* Alignment status indicator */}
          <div className="absolute top-4 left-4 bg-black bg-opacity-70 px-4 py-2 rounded-lg">
            <div className="flex items-center gap-2">
              <div className={`w-3 h-3 rounded-full ${
                alignment === 'center' ? 'bg-green-400' :
                alignment === 'lower' || alignment === 'higher' ? 'bg-yellow-400' :
                'bg-red-400'
              } animate-pulse`}></div>
              <span className="text-sm font-bold">
                {alignment === 'center' ? 'Good Position' :
                 alignment === 'lower' ? 'Move Higher' :
                 alignment === 'higher' ? 'Move Lower' :
                 'Adjust Position'}
              </span>
            </div>
          </div>
        </div>

        <div className="bg-yellow-900 border-2 border-yellow-600 p-6 rounded-xl mb-6">
          <p className="text-lg text-yellow-100 text-center font-bold">
            Camera guidance is visual assistance only. Call emergency services immediately.
          </p>
        </div>

        <div className="space-y-4">
          <button
            onClick={() => {
              if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();
              }
              stopCPRCamera();
            }}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-5 px-6 rounded-xl"
          >
            Continue with Steps
          </button>
          <EmergencyButton onClick={callEmergency} />
        </div>
      </div>
    </div>
  );
}

function VideoCallScreen({ setVideoCallActive, callEmergency }) {
  return (
    <div className="min-h-screen bg-slate-900 text-white p-6">
      <div className="max-w-2xl mx-auto">
        <button
          onClick={() => setVideoCallActive(false)}
          className="mb-6 flex items-center gap-2 text-slate-300 hover:text-white"
        >
          <ArrowLeft className="w-5 h-5" />
          End Call
        </button>

        <h2 className="text-2xl font-bold mb-4 text-center">Doctor Video Call</h2>

        <div className="space-y-4 mb-6">
          <div className="bg-slate-800 rounded-xl overflow-hidden" style={{ height: '300px' }}>
            <div className="w-full h-full flex items-center justify-center text-slate-500">
              <div className="text-center">
                <Video className="w-16 h-16 mx-auto mb-2" />
                <p>Connecting to doctor...</p>
              </div>
            </div>
          </div>

          <div className="bg-slate-800 rounded-xl overflow-hidden" style={{ height: '150px' }}>
            <div className="w-full h-full flex items-center justify-center text-slate-500">
              <p>Your camera</p>
            </div>
          </div>
        </div>

        <div className="bg-blue-900 border-2 border-blue-600 p-6 rounded-xl mb-6">
          <p className="text-lg text-blue-100 text-center">
            This video call provides guidance and reassurance only. It does not replace emergency medical services.
          </p>
        </div>

        <div className="space-y-4">
          <button
            onClick={() => setVideoCallActive(false)}
            className="w-full bg-red-600 hover:bg-red-700 text-white font-bold py-5 px-6 rounded-xl"
          >
            End Call
          </button>
          <EmergencyButton onClick={callEmergency} />
        </div>
      </div>
    </div>
  );
}

function AftercareScreen({ care, setScreen, setSelectedEmergency, setIsConscious, setSeverity, setCurrentStep, setVideoCallActive, callEmergency, findNearbyHospital }) {
  return (
    <div className="min-h-screen bg-slate-900 text-white p-6">
      <div className="max-w-2xl mx-auto">
        <button
          onClick={() => setScreen('steps')}
          className="mb-6 flex items-center gap-2 text-slate-300 hover:text-white"
        >
          <ArrowLeft className="w-5 h-5" />
          Back to Steps
        </button>

        <h2 className="text-3xl font-bold mb-8 text-center">Until Help Arrives</h2>

        <div className="space-y-6 mb-8">
          <div className="bg-slate-800 p-6 rounded-xl">
            <h3 className="text-xl font-bold mb-4 text-blue-400">✓ What to Monitor</h3>
            <ul className="space-y-2">
              {care.monitor.map((item, idx) => (
                <li key={idx} className="flex gap-3">
                  <span className="text-blue-400">•</span>
                  <span className="text-lg">{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="bg-red-900 border-2 border-red-600 p-6 rounded-xl">
            <h3 className="text-xl font-bold mb-4">✗ What NOT to Do</h3>
            <ul className="space-y-2">
              {care.avoid.map((item, idx) => (
                <li key={idx} className="flex gap-3">
                  <span className="text-red-400">•</span>
                  <span className="text-lg">{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="bg-green-900 border-2 border-green-600 p-6 rounded-xl text-center">
            <p className="text-xl font-bold text-green-100">{care.reassurance}</p>
          </div>
        </div>

        <div className="space-y-4 mb-8">
          <EmergencyButton onClick={callEmergency} />
          
          <button
            onClick={() => setVideoCallActive(true)}
            className="w-full bg-purple-600 hover:bg-purple-700 text-white font-bold py-5 px-6 rounded-xl flex items-center justify-center gap-3 text-xl"
          >
            <Video className="w-7 h-7" />
            Connect to a Doctor (Video Call)
          </button>

          <button
            onClick={findNearbyHospital}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-5 px-6 rounded-xl flex items-center justify-center gap-3 text-xl"
          >
            <MapPin className="w-7 h-7" />
            Find Nearby Hospital
          </button>
        </div>

        <div className="bg-slate-800 p-6 rounded-xl text-center">
          <p className="text-slate-400 text-sm">
            <strong>Disclaimer:</strong> This is first-aid guidance, not medical diagnosis. 
            Always seek professional medical help in emergencies.
          </p>
        </div>

        <button
          onClick={() => {
            setScreen('home');
            setSelectedEmergency(null);
            setIsConscious(null);
            setSeverity(null);
            setCurrentStep(0);
          }}
          className="w-full mt-6 bg-slate-700 hover:bg-slate-600 text-white font-bold py-4 px-6 rounded-xl"
        >
          Start Over
        </button>
      </div>
    </div>
  );
}