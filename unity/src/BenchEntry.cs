// SPDX-License-Identifier: MIT
using System;
using System.IO;
using UnityEditor;
using UnityEngine;
namespace Eclipse.VRChatBench {
 [Serializable] public class ControlResults {public string suite="vrchat-ai-benchmark-unity-v0.1";public Verdict[] verdicts;public bool passed;}
 public static class Entry {
  [Serializable] private class PackageVersion {public string version;}
  static void EnvironmentCheck(){
   if(Application.unityVersion!="2022.3.22f1")throw new Exception("Wrong Unity version: "+Application.unityVersion);
   foreach(var p in new[]{"com.vrchat.base","com.vrchat.avatars"}){
    var package=JsonUtility.FromJson<PackageVersion>(File.ReadAllText("Packages/"+p+"/package.json"));
    if(package==null||package.version!="3.10.5")throw new Exception("Wrong SDK package version: "+p);
   }
  }
  static string Arg(string k){var a=Environment.GetCommandLineArgs();int i=Array.IndexOf(a,k);if(i<0||i+1>=a.Length)throw new ArgumentException("Missing "+k);return a[i+1];}
  static void CopyFolder(string src,string dst) {
   Directory.CreateDirectory(dst);
   foreach(var f in Directory.GetFiles(src))File.Copy(f,Path.Combine(dst,Path.GetFileName(f)),true);
   foreach(var d in Directory.GetDirectories(src))CopyFolder(d,Path.Combine(dst,Path.GetFileName(d)));
  }
  static void Finish(string path,object result){File.WriteAllText(path,JsonUtility.ToJson(result,true));}
  public static void Prepare(){
   try{EnvironmentCheck();Fixture.Make(Arg("-benchTask"),"starter");CopyFolder("Assets/Work",Arg("-benchExport"));EditorApplication.Exit(0);}
   catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}
  }
  public static void Score(){
   try{
    EnvironmentCheck();AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
    var v=Evaluator.Score(Arg("-benchTask"),"candidate");Finish(Arg("-benchResult"),v);
    Debug.Log("VRChatBench score "+v.checksPassed+"/"+v.checksTotal+" strict="+v.passed);
    EditorApplication.Exit(v.passed?0:2);
   }catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}
  }
  public static void Controls(){
   try{
    EnvironmentCheck();var output=Arg("-benchExport");Directory.CreateDirectory(output);
    var verdicts=new System.Collections.Generic.List<Verdict>();bool pass=true;
    foreach(var task in Fixture.Tasks)foreach(var variant in Fixture.Variants){
     Fixture.Make(task,variant);
     string path=Path.Combine(output,task,variant);
     if(Directory.Exists(path))throw new Exception("Control output path already exists; choose a fresh run directory");
     CopyFolder("Assets/Work",path);
     var v=Evaluator.Score(task,variant);verdicts.Add(v);
     pass &= v.passed==(variant=="gold");
     Debug.Log("VRChatBench control "+task+" "+variant+" "+v.checksPassed+"/"+v.checksTotal+" strict="+v.passed);
    }
    Finish(Arg("-benchResult"),new ControlResults{verdicts=verdicts.ToArray(),passed=pass});
    EditorApplication.Exit(pass?0:2);
   }catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}
  }
 }
}
