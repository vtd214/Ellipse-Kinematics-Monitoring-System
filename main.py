import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import matplotlib.gridspec as gridspec
import tkinter as tk
from tkinter import messagebox
from matplotlib.patches import Arc

# --- HÀM TẠO GIAO DIỆN NHẬP LIỆU (Giữ nguyên) ---
def get_user_inputs():
    root = tk.Tk()
    root.title("PLC Kinematics Input Panel")
    root.geometry("300x350")
    fields = [
        ("Bán kính Ra (mm):", "100"),
        ("Bán kính Rb (mm):", "50"),
        ("Tâm Xc (mm):", "100.0"),
        ("Tâm Yc (mm):", "100.0"),
        ("Vận tốc F:", "50.0"),
        ("Bước nhảy Revolution:", "0.1")
    ]
    entries = {}
    for i, (label_text, default_val) in enumerate(fields):
        tk.Label(root, text=label_text).pack(pady=2)
        entry = tk.Entry(root, justify='center')
        entry.insert(0, default_val)
        entry.pack(pady=2)
        entries[label_text] = entry
        
    user_data = {}
    def on_start():
        try:
            user_data['ra'] = float(entries["Bán kính Ra (mm):"].get())
            user_data['rb'] = float(entries["Bán kính Rb (mm):"].get())
            user_data['xc'] = float(entries["Tâm Xc (mm):"].get())
            user_data['yc'] = float(entries["Tâm Yc (mm):"].get())
            user_data['f'] = float(entries["Vận tốc F:"].get())
            user_data['rev'] = float(entries["Bước nhảy Revolution:"].get())
            root.destroy()
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng chỉ nhập số!")
            
    tk.Button(root, text="START SIMULATION", command=on_start, bg="#00b894", fg="white", font=('bold')).pack(pady=20)
    root.mainloop()
    return user_data

# --- HÀM MAIN: CHỨA TOÀN BỘ LOGIC THỰC THI ---
def main():
    # 1. Lấy dữ liệu đầu vào
    inputs = get_user_inputs()
    if not inputs: 
        return # Thoát nếu người dùng đóng cửa sổ nhập liệu

    ra, rb = inputs['ra'], inputs['rb']
    x_center, y_center = inputs['xc'], inputs['yc']
    F, revolution = inputs['f'], inputs['rev']

    # 2. Thuật toán tính toán (Logic PLC)
    theta_list = np.arange(0, 2 * np.pi + revolution, revolution)
    results = []

    for step, theta in enumerate(theta_list):
        tx = x_center + ra * np.cos(theta)
        ty = y_center + rb * np.sin(theta)
        vx = -ra * np.sin(theta)
        
        f_sq = F**2
        vx_sq = vx**2
        delta_raw = f_sq - vx_sq
        
        if delta_raw >= 0:
            vy_calc = np.sqrt(delta_raw)
        else:
            vy_calc = np.sqrt(delta_raw * -1)
        
        vy = vy_calc if np.cos(theta) >= 0 else -vy_calc
        
        results.append({
            'step': step, 'theta': theta, 'tx': tx, 'ty': ty, 
            'vx': vx, 'vy': vy, 'delta': delta_raw, 'f2': f_sq, 'vx2': vx_sq
        })

    # 3. Thiết lập đồ họa Matplotlib
    fig = plt.figure(figsize=(16, 9))
    gs = gridspec.GridSpec(1, 2, width_ratios=[2, 1]) 
    ax_sim = fig.add_subplot(gs[0])
    ax_sim.set_aspect('equal')
    ax_sim.grid(True, linestyle=':', alpha=0.5)
    ax_table = fig.add_subplot(gs[1])
    ax_table.axis('off')

    full_t = np.linspace(0, 2*np.pi, 200)
    ax_sim.plot(x_center + ra*np.cos(full_t), y_center + rb*np.sin(full_t), 'k--', alpha=0.1)
    point, = ax_sim.plot([], [], 'ro', markersize=10, zorder=6)
    vel_arrow = ax_sim.quiver(0, 0, 0, 0, color='blue', scale=F*5, zorder=5)

    # Hiển thị thông số Ra và Rb
    ax_sim.annotate('', xy=(x_center + ra, y_center), xytext=(x_center, y_center), arrowprops=dict(arrowstyle='<->', color='purple', lw=1.5))
    ax_sim.text(x_center + ra/2, y_center - 15, f'Ra={ra}', color='purple', ha='center', va='top', fontsize=9, fontweight='bold', bbox=dict(facecolor='white', alpha=0.6, edgecolor='none'))
    ax_sim.annotate('', xy=(x_center, y_center + rb), xytext=(x_center, y_center), arrowprops=dict(arrowstyle='<->', color='red', lw=1.5))
    ax_sim.text(x_center - 15, y_center + rb/2, f'Rb={rb}', color='red', va='center', ha='right', rotation=90, fontsize=9, fontweight='bold', bbox=dict(facecolor='white', alpha=0.6, edgecolor='none'))

    theta_line, = ax_sim.plot([], [], 'orange', linestyle='-', linewidth=1.5, alpha=0.8, zorder=3)
    theta_label = ax_sim.text(0, 0, '', fontsize=10, fontweight='bold', color='darkorange', zorder=7)
    arc_radius = ra * 0.2
    angle_arc = Arc((x_center, y_center), arc_radius*2, arc_radius*2, angle=0, theta1=0, theta2=0, color='orange', linewidth=2, zorder=4)
    ax_sim.add_patch(angle_arc)

    line_x = ax_sim.axhline(0, color='green', linewidth=1, alpha=0.4, zorder=2)
    line_y = ax_sim.axvline(0, color='red', linewidth=1, alpha=0.4, zorder=2)

    stats_text = ax_sim.text(0.02, 0.98, '', transform=ax_sim.transAxes, fontsize=8, verticalalignment='top', family='monospace', bbox=dict(boxstyle='round', facecolor='white', edgecolor='navy', alpha=0.8))
    table_text = ax_table.text(0.05, 1.0, '', transform=ax_table.transAxes, fontsize=9, verticalalignment='top', family='monospace', bbox=dict(boxstyle='square,pad=0.5', facecolor='#f8f9fa', edgecolor='black', alpha=1))

    ax_sim.set_xlim(x_center - ra - 100, x_center + ra + 100)
    ax_sim.set_ylim(y_center - rb - 100, y_center + rb + 100)
    ax_sim.set_title("PLC KINEMATICS MONITORING SYSTEM", weight='bold', pad=15)

    # 4. Điều khiển Animation
    state = {'anim_running': True} # Dùng dictionary để biến có thể truy cập bên trong hàm con

    def toggle_pause(event):
        if state['anim_running']:
            ani.pause()
            state['anim_running'] = False
        else:
            ani.resume()
            state['anim_running'] = True

    fig.canvas.mpl_connect('key_press_event', lambda e: toggle_pause(e) if e.key == ' ' else None)
    fig.canvas.mpl_connect('button_press_event', lambda e: toggle_pause(e) if e.button == 1 else None)

    # 5. Hàm cập nhật khung hình
    def update(frame):
        d = results[frame]
        point.set_data([d['tx']], [d['ty']])
        vel_arrow.set_offsets([d['tx'], d['ty']])
        vel_arrow.set_UVC(d['vx'], d['vy'])
        
        theta_line.set_data([x_center, d['tx']], [y_center, d['ty']])
        theta_label.set_position((d['tx'] + 10, d['ty'] + 10))
        theta_label.set_text(f"θ={d['theta']:.3f}")
        angle_arc.theta2 = np.degrees(d['theta']) % 360
        line_x.set_ydata([d['ty'], d['ty']])
        line_y.set_xdata([d['tx'], d['tx']])
        
        content = (
            f" [1. INPUTS] \nRa: {ra} | Rb: {rb}\nXc: {x_center} | Yc: {y_center}\nF : {F} | dθ: {revolution}\n"
            f"-------------------------------\n"
            f" [2. LOGIC STEP {d['step']:03}]\n"
            f"θ      = {d['theta']:.3f} rad\n"
            f"sin(θ) = {np.sin(d['theta']):.3f}\n"
            f"cos(θ) = {np.cos(d['theta']):.3f}\n"
            f"-------------------------------\n"
            f" [3. CALCULATIONS]\n"
            f" Vx    = {d['vx']:.2f}\n" 
            f" F^2   = {d['f2']:.1f}\n"
            f" Vx^2  = {d['vx2']:.1f}\n"
            f" Δ     = {d['delta']:.1f}\n"
            f" Vy    = {d['vy']:.2f}\n"
            f"-------------------------------\n"
            f" [4. OUTPUTS]\nTarget X: {d['tx']:>8.2f}\nTarget Y: {d['ty']:>8.2f}\nVel X : {d['vx']:>8.2f}\nVel Y : {d['vy']:>8.2f}"
        )
        stats_text.set_text(content)
        
        header = " [ REAL-TIME DATA LOGGER ]\n--------------------------------------\n"
        header += f"{'θ':>6} | {'Target_X':>8} | {'Target_Y':>8} | {'Vx':>7} | {'Vy':>7}\n--------------------------------------\n"
        rows = ""
        display_count = 35 
        start_idx = max(0, frame - display_count + 1)
        for i in range(start_idx, frame + 1):
            r = results[i]
            rows += f"{'▶' if i == frame else ' '}{r['theta']:6.3f} | {r['tx']:8.1f} | {r['ty']:8.1f} | {r['vx']:7.1f} | {r['vy']:7.1f}\n"
        
        table_text.set_text(header + rows)
        return point, vel_arrow, stats_text, table_text, line_x, line_y, theta_line, theta_label, angle_arc

    ani = FuncAnimation(fig, update, frames=len(results), interval=100, blit=True)
    plt.tight_layout()
    plt.show()

# --- ĐIỂM KÍCH HOẠT CHƯƠNG TRÌNH ---
if __name__ == "__main__":
    main()