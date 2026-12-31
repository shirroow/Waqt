import java.io.*;
import java.security.*;
import java.security.cert.X509Certificate;
import com.android.apksig.*;
import java.util.*;
class Sign {
 public static void main(String[] args)throws Exception{
    KeyStore keys=KeyStore.getInstance("PKCS12");
    char[] password=System.getenv("WAQT_STORE").toCharArray();
    try(FileInputStream in=new FileInputStream("private/signing.p12")){keys.load(in,password);}
    PrivateKey key=(PrivateKey)keys.getKey("waqt",password);
    X509Certificate cert=(X509Certificate)keys.getCertificate("waqt");
    ApkSigner.SignerConfig signer=new ApkSigner.SignerConfig.Builder("waqt",key,Collections.singletonList(cert)).build();
    File out=new File(args[0]);
    new ApkSigner.Builder(Collections.singletonList(signer)).setInputApk(new File("build/unsigned.apk")).setOutputApk(out).setMinSdkVersion(26).setV1SigningEnabled(false).setV2SigningEnabled(true).setV3SigningEnabled(true).setV4SigningEnabled(false).build().sign();
    ApkVerifier.Result result=new ApkVerifier.Builder(out).build().verify();
    if(!result.isVerified())throw new IOException(result.getErrors().toString());
    System.out.println("Signature verified v2="+result.isVerifiedUsingV2Scheme()+" v3="+result.isVerifiedUsingV3Scheme());
 }
}
