#!/bin/bash
# NEXUS WiFi Radar - Audio System Test
# Verifies sound output and beeper functionality

echo "🔊 Testing NEXUS audio system..."

# Check ALSA
echo ""
echo "Checking audio devices..."
arecord -l 2>/dev/null | grep "List of CAPTURE devices" || echo "⚠️  ALSA capture not available"
aplay -l 2>/dev/null | grep "List of PLAYBACK devices" || echo "⚠️  ALSA playback not available"

# Test speaker output
echo ""
echo "Testing speaker output (5 seconds)..."
speaker-test -t sine -f 1000 -l 1 2>/dev/null || echo "⚠️  speaker-test not available"

# Test beeper tone
echo ""
echo "Testing system beeper..."
printf '\a' && sleep 0.1

# Show audio configuration
echo ""
echo "Audio Configuration:"
echo "──────────────────"
python3 -c "import ossaudiodev; print('✅ Audio device support available')" 2>/dev/null || echo "⚠️  No native audio library"

# Test volume
echo ""
echo "Current volume levels:"
amixer get Master 2>/dev/null | tail -1 || echo "⚠️  Could not read volume"

echo ""
echo "✅ Audio test complete!"
