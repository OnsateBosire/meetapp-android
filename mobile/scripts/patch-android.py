from pathlib import Path
manifest = Path("android/app/src/main/AndroidManifest.xml")
if not manifest.exists():
    raise SystemExit("AndroidManifest.xml not found. Run npx cap add android first.")
text = manifest.read_text()
permissions = [
    '    <uses-permission android:name="android.permission.INTERNET" />',
    '    <uses-permission android:name="android.permission.CAMERA" />',
    '    <uses-permission android:name="android.permission.RECORD_AUDIO" />',
    '    <uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />',
    '    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />',
    '    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES" />',
    '    <uses-permission android:name="android.permission.READ_MEDIA_VIDEO" />'
]
for permission in permissions:
    if permission not in text:
        text = text.replace("<application", permission + "\n    <application", 1)
feature = '    <uses-feature android:name="android.hardware.camera" android:required="false" />'
if feature not in text:
    text = text.replace("<application", feature + "\n    <application", 1)
filters = '''
            <intent-filter android:autoVerify="true">
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="https" android:host="meetapp.pythonanywhere.com" android:pathPrefix="/content/" />
            </intent-filter>
            <intent-filter android:autoVerify="true">
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="https" android:host="meetapp.pythonanywhere.com" android:pathPrefix="/profiles/" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="meetapp" />
            </intent-filter>
'''
if 'android:pathPrefix="/content/"' not in text:
    text = text.replace("</activity>", filters + "\n        </activity>", 1)
manifest.write_text(text)
activity = Path("android/app/src/main/java/com/margrens/meetapp/MainActivity.java")
activity.parent.mkdir(parents=True, exist_ok=True)
activity.write_text('''package com.margrens.meetapp;
import android.Manifest;
import android.content.pm.PackageManager;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import com.getcapacitor.BridgeActivity;
import java.util.ArrayList;
import java.util.List;

public class MainActivity extends BridgeActivity {
    private PermissionRequest pendingRequest;
    private static final int MEDIA_REQUEST = 7412;
    @Override public void onStart() {
        super.onStart();
        getBridge().getWebView().setWebChromeClient(new WebChromeClient() {
            @Override public void onPermissionRequest(PermissionRequest request) {
                runOnUiThread(() -> requestWebMediaPermissions(request));
            }
            @Override public void onPermissionRequestCanceled(PermissionRequest request) {
                if (pendingRequest == request) pendingRequest = null;
            }
        });
    }
    private void requestWebMediaPermissions(PermissionRequest request) {
        List<String> missing = new ArrayList<>();
        for (String resource : request.getResources()) {
            if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource) && checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) missing.add(Manifest.permission.CAMERA);
            if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource) && checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) missing.add(Manifest.permission.RECORD_AUDIO);
        }
        if (missing.isEmpty()) { request.grant(request.getResources()); return; }
        pendingRequest = request;
        requestPermissions(missing.toArray(new String[0]), MEDIA_REQUEST);
    }
    @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] results) {
        super.onRequestPermissionsResult(requestCode, permissions, results);
        if (requestCode != MEDIA_REQUEST || pendingRequest == null) return;
        PermissionRequest request = pendingRequest; pendingRequest = null;
        boolean allowed = true;
        for (String resource : request.getResources()) {
            if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource)) allowed &= checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED;
            if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource)) allowed &= checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED;
        }
        if (allowed) request.grant(request.getResources()); else request.deny();
    }
    @Override public void onDestroy() {
        if (pendingRequest != null) { pendingRequest.deny(); pendingRequest = null; }
        super.onDestroy();
    }
}
''')
print("Manifest permissions and native WebView media permission bridge configured.")
