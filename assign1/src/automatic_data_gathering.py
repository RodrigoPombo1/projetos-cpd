# o código deste ficheiro foi feito com bastante ajuda do chatgpt
# este ficheiro serve para automatizar o processo de angariação de dados
# corre os programas várias vezes com valores diferentes e vai guardando os resultados num ficheiro data.csv (criado automaticamente dentro da pasta bin)
# este ficheiro data.csv depois será importado para um programa como excel para poder ser trabalhado e analisado

import os
import subprocess
import csv

def run_cpp_program(option, matrix_size, block_size=None):
    """
    Runs the compiled C++ matrixproduct binary with a given option, matrix size, and optional block size. Returns (execution_time, L1_dcm, L2_dcm).
    """
    # Build the command sequence for interactive input
    # We'll supply input lines to the subprocess:
    #  1) option
    #  2) matrix_size
    #  3) block_size (if needed)
    #  0) end
    input_lines = f"{option}\n{matrix_size}\n"
    if block_size is not None:
        input_lines += f"{block_size}\n"
    input_lines += "0\n"

    # Run make to ensure matrixproduct is built
    subprocess.run(["make", "matrixproduct"], capture_output=True)
    
    # Run the binary
    process = subprocess.Popen(
        ["./bin/matrixproduct"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    out, err = process.communicate(input=input_lines)

    # Parse output for time and PAPI data
    # Time is shown as "Time: xxx seconds"
    # L1 DCM: <value>
    # L2 DCM: <value>
    # We'll extract them with a few simple string operations
    execution_time = ""
    l1_dcm = ""
    l2_dcm = ""

    for line in out.splitlines():
        if "Time:" in line:
            # Example: Time: 0.123 seconds
            execution_time = line.split(":")[-1].strip().split()[0]
        elif "L1 DCM:" in line:
            # Example: L1 DCM: 12345
            l1_dcm = line.split(":")[-1].strip()
        elif "L2 DCM:" in line:
            l2_dcm = line.split(":")[-1].strip()

    return execution_time, l1_dcm, l2_dcm

def run_java_program(option, matrix_size, block_size=None):
    """
    Runs the Java version with a given option, matrix size, and optional block size. Returns (execution_time) only.
    """
    # Compile Java
    subprocess.run(["javac", "matrixproduct.java"], capture_output=True)
    
    input_lines = f"{option}\n{matrix_size}\n"
    if block_size is not None:
        input_lines += f"{block_size}\n"
    input_lines += "0\n"

    process = subprocess.Popen(
        ["java", "matrixproduct"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    out, err = process.communicate(input=input_lines)

    # Parse output for time (no cache misses for Java because we don't use PAPI there)
    execution_time = ""
    for line in out.splitlines():
        if "Time:" in line:
            execution_time = line.split(":")[-1].strip().split()[0]

    return execution_time

def main():
    # Remove previous data.csv if present
    if os.path.exists("data.csv"):
        os.remove("data.csv")

    # Define columns in data.csv
    fieldnames = [
        "language",
        "algorithm",
        "matrix_size",
        "block_size",
        "execution_time",
        "L1_DCM",
        "L2_DCM"
    ]

    # Create and open data.csv
    with open("data.csv", mode="w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        # Matrix sizes
        sizes_1 = range(600, 3001, 400)  # 600 to 3000 step 400 (used in all options)
        sizes_2 = range(4096, 10241, 2048)  # 4096 to 10240 step 2048 (used for option 3)
        
        # Block sizes
        block_size_list = [128, 256, 512] # used for the block size (used for option 3)
        
        ####################
        ### C++
        ####################
        # Options: 1,2,3,4,5
        # Option 3 is block multiplication (we handle block size separately)
        # We'll do the standard matrix sizes first
        for s in sizes_1:
            # 1) Multiplication
            time_, l1, l2 = run_cpp_program(option=1, matrix_size=s)
            writer.writerow({
                "language": "C++",
                "algorithm": "Multiplication",
                "matrix_size": s,
                "block_size": "",
                "execution_time": time_,
                "L1_DCM": l1,
                "L2_DCM": l2
            })
            # 2) Line Multiplication
            time_, l1, l2 = run_cpp_program(option=2, matrix_size=s)
            writer.writerow({
                "language": "C++",
                "algorithm": "Line Multiplication",
                "matrix_size": s,
                "block_size": "",
                "execution_time": time_,
                "L1_DCM": l1,
                "L2_DCM": l2
            })
            # 3) Block Multiplication (need block size)
            # we do it for every size in the block sizes list
            for current_block_size in block_size_list:
                time_, l1, l2 = run_cpp_program(option=3, matrix_size=s, block_size=current_block_size)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Block Multiplication",
                    "matrix_size": s,
                    "block_size": current_block_size,
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })
            # 4) Line Multiplication MultiCore Listing 1
            time_, l1, l2 = run_cpp_program(option=4, matrix_size=s)
            writer.writerow({
                "language": "C++",
                "algorithm": "Line Multiplication MultiCore Listing 1",
                "matrix_size": s,
                "block_size": "",
                "execution_time": time_,
                "L1_DCM": l1,
                "L2_DCM": l2
            })
            # 5) Line Multiplication MultiCore Listing 2
            time_, l1, l2 = run_cpp_program(option=5, matrix_size=s)
            writer.writerow({
                "language": "C++",
                "algorithm": "Line Multiplication MultiCore Listing 2",
                "matrix_size": s,
                "block_size": "",
                "execution_time": time_,
                "L1_DCM": l1,
                "L2_DCM": l2
            })

        # Then we'll run the block multiplication again for sizes_2
        for s in sizes_2:
            # we do it for every size in the block sizes list
            for current_block_size in block_size_list:
                time_, l1, l2 = run_cpp_program(option=3, matrix_size=s, block_size=current_block_size)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Block Multiplication (large sizes)",
                    "matrix_size": s,
                    "block_size": current_block_size,
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })

        ####################
        ### Java
        ####################
        # Options: 1,2,3
        for s in sizes_1:
            # 1) Multiplication
            time_ = run_java_program(option=1, matrix_size=s)
            writer.writerow({
                "language": "Java",
                "algorithm": "Multiplication",
                "matrix_size": s,
                "block_size": "",
                "execution_time": time_,
                "L1_DCM": "",
                "L2_DCM": ""
            })
            # 2) Line Multiplication
            time_ = run_java_program(option=2, matrix_size=s)
            writer.writerow({
                "language": "Java",
                "algorithm": "Line Multiplication",
                "matrix_size": s,
                "block_size": "",
                "execution_time": time_,
                "L1_DCM": "",
                "L2_DCM": ""
            })
            # 3) Block Multiplication
            # we do it for every size in the block sizes list
            for current_block_size in block_size_list:
                time_ = run_java_program(option=3, matrix_size=s, block_size=current_block_size)
                writer.writerow({
                    "language": "Java",
                    "algorithm": "Block Multiplication",
                    "matrix_size": s,
                    "block_size": current_block_size,
                    "execution_time": time_,
                    "L1_DCM": "",
                    "L2_DCM": ""
                })

if __name__ == "__main__":
    main()