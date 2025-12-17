# OCR Translation Frontend

React Native (Expo) application for capturing images and displaying translation results.

## Features

- **Camera Integration**: Take photos directly in the app
- **Gallery Access**: Select existing images
- **Language Selection**: Choose from 30+ target languages
- **Interactive Translation**: Long-press words for individual translations
- **Cross-platform**: iOS, Android, and Web support

## Quick Start

### Prerequisites
- Node.js 18+
- npm or yarn
- Expo CLI (installed automatically)

### Installation

```bash
# Install dependencies
npm install

# Start development server
npx expo start
```

### Running the App

After starting the development server:
- Press `w` - Open in web browser
- Press `a` - Open on Android emulator/device
- Press `i` - Open on iOS simulator (macOS only)
- Scan QR code - Open on physical device with Expo Go app

## Configuration

### API URL

Update the backend URL in `constants/config.ts`:

```typescript
export const API_BASE_URL = __DEV__ 
  ? 'http://localhost:8000'      // Development
  : 'https://api.yourapp.com';   // Production
```

For testing on physical devices, use your computer's IP:
```typescript
export const API_BASE_URL = 'http://192.168.1.100:8000';
```

### App Icons and Splash Screen

Replace placeholder images in `assets/`:
- `icon.png` - App icon (1024x1024)
- `adaptive-icon.png` - Android adaptive icon (1024x1024)
- `splash.png` - Splash screen (1284x2778)
- `favicon.png` - Web favicon (32x32)

## Project Structure

```
frontend/
├── app/                    # Expo Router screens
│   ├── _layout.tsx        # Root layout
│   ├── index.tsx          # Home screen
│   └── results.tsx        # Results screen
├── components/            # Reusable components
│   ├── ImagePickerButtons.tsx
│   ├── LanguageSelector.tsx
│   ├── ImagePreview.tsx
│   ├── LoadingOverlay.tsx
│   ├── InteractiveText.tsx
│   ├── ResultsView.tsx
│   └── ErrorView.tsx
├── services/              # API layer
│   └── api.ts
├── store/                 # State management
│   └── translationStore.ts
├── hooks/                 # Custom hooks
│   └── useImagePicker.ts
├── types/                 # TypeScript definitions
│   └── api.ts
├── constants/             # Config and theme
│   ├── config.ts
│   └── theme.ts
├── assets/                # Images and fonts
├── app.json               # Expo configuration
├── package.json
└── tsconfig.json
```

## Key Components

### ImagePickerButtons
Camera and gallery selection buttons.

### LanguageSelector
Dropdown for choosing target translation language. Saves preference to AsyncStorage.

### ImagePreview
Displays selected image with remove and process buttons.

### InteractiveText
Renders text where each word can be long-pressed for individual translation.

### ResultsView
Tabbed view showing original and translated text with document structure.

## State Management

Uses Zustand for global state:

```typescript
const {
  isProcessing,
  currentResult,
  targetLanguage,
  processImage,
  getWordTranslation,
} = useTranslationStore();
```

## Permissions

The app requests these permissions:
- **Camera**: To take photos of text
- **Photo Library**: To select existing images

Permissions are requested at runtime and configured in `app.json`.

## Building for Production

### Web
```bash
npx expo export --platform web
```

### Android APK/AAB
```bash
npx eas build --platform android
```

### iOS IPA
```bash
npx eas build --platform ios
```

See [Expo Build docs](https://docs.expo.dev/build/introduction/) for more details.

## Troubleshooting

### Camera Not Working
- **iOS Simulator**: Use gallery instead (camera not supported)
- **Physical Device**: Check permissions in device settings
- **Web**: Camera access requires HTTPS (except localhost)

### Network Errors
- Verify backend is running
- Use correct IP for mobile devices
- Check CORS settings in backend

### TypeScript Errors
```bash
npm run typecheck
```

### Build Issues
```bash
# Clear cache
npx expo start --clear

# Reinstall dependencies
rm -rf node_modules
npm install
```

## Development

### Type Checking
```bash
npm run typecheck
```

### Linting
```bash
npm run lint
```

### Testing
```bash
npm test
```

## Theme Customization

Edit `constants/theme.ts` to customize:
- Colors (dark theme with cyan/amber accents)
- Spacing
- Font sizes
- Border radius
- Shadows

## License

MIT

